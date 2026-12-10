"""Finds faint text-like edges with no strong edges nearby, using difference filters (no learned weights)."""
import io, numpy as np
from PIL import Image

def scan_image(data, block=32):
    img = Image.open(io.BytesIO(data)); img.thumbnail((1200, 1200))
    g = np.asarray(img.convert("L"), dtype=np.int16)
    edge = np.maximum(np.abs(np.diff(g, axis=1))[:-1, :], np.abs(np.diff(g, axis=0))[:, :-1])
    faint, strong = (edge >= 3) & (edge <= 30), edge > 60
    boxes = []
    for y in range(0, edge.shape[0] - block + 1, block):
        for x in range(0, edge.shape[1] - block + 1, block):
            if faint[y:y+block, x:x+block].sum() >= 60 and not strong[y:y+block, x:x+block].any(): boxes.append([x, y, block, block])
    hit = len(boxes) >= 2
    return {"status": "QUARANTINED_SECURITY" if hit else "CLEAN_IMAGE", "flagged_blocks": len(boxes), "boxes": boxes[:8],
            "rules": [{"rule_id": "DOORMAN-IMG-001", "rule_name": "low_contrast_text"}] if hit else [],
            "note": "Heuristic. Misses text fainter than 3 levels. Speckle or dust of 3+ levels, and busy photos, can cause false alarms."}
