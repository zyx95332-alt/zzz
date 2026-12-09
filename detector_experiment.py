"""Reproducible toy object detector experiment using NumPy and Pillow.

The data are generated locally: one bright rectangle on a noisy dark background.
This is a controlled educational experiment, not a benchmark or a real-world dataset.
Run: python detector_experiment.py --output results
"""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw


SEED = 20261122
SIDE = 24


def sample_image(rng):
    """Return RGB pixels in [0,1] and normalized cx,cy,w,h ground truth."""
    pixels = np.clip(rng.normal(0.045, 0.025, (SIDE, SIDE, 3)), 0, 1)
    width = int(rng.integers(5, 12))
    height = int(rng.integers(5, 12))
    left = int(rng.integers(0, SIDE - width + 1))
    top = int(rng.integers(0, SIDE - height + 1))
    pixels[top:top + height, left:left + width] = np.clip(
        rng.normal(0.88, 0.04, (height, width, 3)), 0, 1
    )
    target = np.array([
        (left + width / 2) / SIDE,
        (top + height / 2) / SIDE,
        width / SIDE,
        height / SIDE,
    ], dtype=np.float32)
    return pixels.astype(np.float32), target


def make_data(seed, count):
    rng = np.random.default_rng(seed)
    xs, ys = zip(*(sample_image(rng) for _ in range(count)))
    return np.stack(xs).reshape(count, -1), np.stack(ys)


class MLPDetector:
    """Small fully connected detector predicting one normalized bounding box."""
    def __init__(self, hidden, seed):
        rng = np.random.default_rng(seed)
        self.w1 = rng.normal(0, np.sqrt(2 / (SIDE * SIDE * 3)), (SIDE * SIDE * 3, hidden)).astype(np.float32)
        self.b1 = np.zeros(hidden, np.float32)
        self.w2 = rng.normal(0, np.sqrt(2 / hidden), (hidden, hidden)).astype(np.float32)
        self.b2 = np.zeros(hidden, np.float32)
        self.w3 = rng.normal(0, np.sqrt(1 / hidden), (hidden, 4)).astype(np.float32)
        self.b3 = np.zeros(4, np.float32)
        self.params = [self.w1, self.b1, self.w2, self.b2, self.w3, self.b3]
        self.m = [np.zeros_like(p) for p in self.params]
        self.v = [np.zeros_like(p) for p in self.params]
        self.step = 0

    @staticmethod
    def sigmoid(x):
        return 1 / (1 + np.exp(-np.clip(x, -30, 30)))

    def forward(self, x):
        z1 = x @ self.w1 + self.b1
        h1 = np.maximum(z1, 0)
        z2 = h1 @ self.w2 + self.b2
        h2 = np.maximum(z2, 0)
        out = self.sigmoid(h2 @ self.w3 + self.b3)
        return z1, h1, z2, h2, out

    def train_batch(self, x, y, lr=0.001):
        z1, h1, z2, h2, out = self.forward(x)
        n = len(x)
        delta = 2 * (out - y) * out * (1 - out) / n
        grads = [None] * len(self.params)
        d2 = (delta @ self.w3.T) * (z2 > 0)
        grads[2] = h1.T @ d2
        grads[3] = d2.sum(axis=0)
        d1 = (d2 @ self.w2.T) * (z1 > 0)
        grads[0] = x.T @ d1
        grads[1] = d1.sum(axis=0)
        grads[4] = h2.T @ delta
        grads[5] = delta.sum(axis=0)
        self.step += 1
        for i, (p, g) in enumerate(zip(self.params, grads)):
            self.m[i] = 0.9 * self.m[i] + 0.1 * g
            self.v[i] = 0.999 * self.v[i] + 0.001 * (g * g)
            mhat = self.m[i] / (1 - 0.9 ** self.step)
            vhat = self.v[i] / (1 - 0.999 ** self.step)
            p -= lr * mhat / (np.sqrt(vhat) + 1e-8)
        return float(np.mean((out - y) ** 2))

    def predict(self, x):
        return self.forward(x)[-1]


def iou_xywh(a, b):
    ax1, ay1 = a[:2] - a[2:] / 2
    ax2, ay2 = a[:2] + a[2:] / 2
    bx1, by1 = b[:2] - b[2:] / 2
    bx2, by2 = b[:2] + b[2:] / 2
    iw = max(0., min(ax2, bx2) - max(ax1, bx1))
    ih = max(0., min(ay2, by2) - max(ay1, by1))
    inter = iw * ih
    return inter / max((ax2-ax1)*(ay2-ay1) + (bx2-bx1)*(by2-by1) - inter, 1e-9)


def evaluate(pred, truth):
    ious = np.array([iou_xywh(p, t) for p, t in zip(pred, truth)])
    center_px = np.linalg.norm(pred[:, :2] - truth[:, :2], axis=1) * SIDE
    return {
        "mean_iou": float(ious.mean()),
        "recall_iou_0_5": float((ious >= 0.5).mean()),
        "mean_center_error_px": float(center_px.mean()),
        "iou_std": float(ious.std()),
    }


def draw_examples(x, truth, pred, output):
    output.mkdir(parents=True, exist_ok=True)
    for idx in range(min(6, len(x))):
        arr = (x[idx].reshape(SIDE, SIDE, 3) * 255).clip(0, 255).astype(np.uint8)
        image = Image.fromarray(arr).resize((384, 384), Image.Resampling.NEAREST)
        draw = ImageDraw.Draw(image)
        for box, color, label in ((truth[idx], "#19c37d", "GT"), (pred[idx], "#ff4b4b", "Pred")):
            cx, cy, w, h = box
            coords = ((cx-w/2)*384, (cy-h/2)*384, (cx+w/2)*384, (cy+h/2)*384)
            draw.rectangle(coords, outline=color, width=3)
            draw.text((coords[0]+3, coords[1]+3), label, fill=color)
        image.save(output / f"example_{idx+1}.png")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path("results"))
    parser.add_argument("--epochs", type=int, default=18)
    parser.add_argument("--train-size", type=int, default=900)
    parser.add_argument("--test-size", type=int, default=240)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    x_train, y_train = make_data(SEED, args.train_size)
    x_test, y_test = make_data(SEED + 1, args.test_size)
    summary = {"setup": {"seed": SEED, "image_side": SIDE, "train_size": args.train_size,
                         "test_size": args.test_size, "epochs": args.epochs,
                         "batch_size": 32, "optimizer": "Adam", "loss": "box-coordinate MSE"},
               "models": {}}
    rng = np.random.default_rng(SEED + 2)
    for hidden in (16, 64):
        model = MLPDetector(hidden, SEED + hidden)
        losses = []
        for epoch in range(args.epochs):
            order = rng.permutation(len(x_train))
            batch_losses = []
            for start in range(0, len(order), 32):
                ids = order[start:start+32]
                batch_losses.append(model.train_batch(x_train[ids], y_train[ids]))
            losses.append(float(np.mean(batch_losses)))
        pred = model.predict(x_test)
        metrics = evaluate(pred, y_test)
        summary["models"][f"MLP-{hidden}"] = {**metrics, "final_train_loss": losses[-1], "loss_curve": losses}
        if hidden == 64:
            draw_examples(x_test, y_test, pred, args.output / "examples")
            np.savez_compressed(args.output / "predictions.npz", predictions=pred, targets=y_test)
    baseline = np.tile(np.array([0.5, 0.5, 8.0/SIDE, 8.0/SIDE], np.float32), (len(y_test), 1))
    summary["baseline_constant_box"] = evaluate(baseline, y_test)
    (args.output / "metrics.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

