import cv2 as cv
import numpy as np


def locate(ref, rgba, scales=(1.0,)):
    H, W = ref.shape[:2]
    gray = cv.cvtColor(ref, cv.COLOR_BGR2GRAY)
    options = []
    for scale in scales:
        if not np.isfinite(scale) or scale <= 0:
            raise ValueError("invalid scale")
        if (
            min(rgba.shape[:2]) * scale < 2
            or rgba.shape[0] * scale > H + 0.5
            or rgba.shape[1] * scale > W + 0.5
        ):
            continue
        img = cv.resize(rgba, None, fx=scale, fy=scale, interpolation=cv.INTER_AREA)
        h, w = img.shape[:2]
        if h > H or w > W:
            continue
        step = max(1, min(6, min(w, h) // 13))

        def shrink(x, step=step):
            return cv.resize(
                x, (x.shape[1] // step, x.shape[0] // step), interpolation=cv.INTER_AREA
            )

        mask = np.uint8(img[:, :, 3] > 240) * 255
        target = cv.cvtColor(img, cv.COLOR_BGRA2GRAY)
        small = np.uint8(shrink(mask) > 170) * 255
        if cv.countNonZero(small) < 20 or cv.meanStdDev(target, mask=mask)[1][0, 0] < 5:
            continue

        def score(area, patch, m):
            q = cv.matchTemplate(area, patch, cv.TM_CCOEFF_NORMED, mask=m)
            q[~np.isfinite(q) | (q > 1.001)] = -1
            return q

        peaks = score(shrink(gray), shrink(target), small)
        for _ in range(5):
            _, v, _, (x, y) = cv.minMaxLoc(peaks)
            if v < 0.23:
                break
            r = max(4, min(w, h) // step // 4)
            peaks[max(0, y - r) : y + r + 1, max(0, x - r) : x + r + 1] = -1
            a, b = max(0, (x - 2) * step), max(0, (y - 2) * step)
            area = gray[b : (y + 2) * step + h, a : (x + 2) * step + w]
            if area.shape[0] < h or area.shape[1] < w:
                continue
            _, corr, _, (dx, dy) = cv.minMaxLoc(score(area, target, mask))
            x, y = a + dx, b + dy
            err = np.max(cv.absdiff(ref[y : y + h, x : x + w], img[:, :, :3]), axis=2)
            agreement = cv.countNonZero(
                (err <= 15).astype("uint8") & mask
            ) / cv.countNonZero(mask)
            options.append(
                (0.5 * corr + 0.5 * agreement, [x, y, w, h], corr, agreement)
            )
    if not options:
        return None, {"reason": "insufficient contrast or overlap"}
    options.sort(reverse=True)
    best, box, corr, agreement = options[0]
    gap = best - (options[1][0] if len(options) > 1 else 0)
    reason = "ambiguous" if gap < 0.09 else "weak" if best < 0.66 else "review"
    return box if reason == "review" else None, {
        "reason": reason,
        "candidate": box,
        "score": round(best, 4),
        "margin": round(gap, 4),
    }
