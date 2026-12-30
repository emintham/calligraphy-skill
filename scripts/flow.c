/* Average each pixel along the brush stroke it lies on (a line integral along the local stroke direction). Called by flow.py, which
   prepares the direction field. In numpy this is limited by memory speed and stalls when run in parallel, hence C.
   a = image, tx ty = stroke direction, coherence = how clear that direction is (0-1), near = pixels close enough to ink to bother with. */
#include <math.h>

static inline float sample(const float *a, int h, int w, float x, float y) {
  if (x < 0) x = 0;
  if (y < 0) y = 0;
  if (x > w - 1.001f) x = w - 1.001f;
  if (y > h - 1.001f) y = h - 1.001f;
  int i = x, j = y;
  float u = x - i, v = y - j;
  const float *p = a + j * w + i;
  return (1 - v) * ((1 - u) * p[0] + u * p[1]) + v * ((1 - u) * p[w] + u * p[w + 1]);
}

void flow(const float *a, const float *tx, const float *ty, const float *coherence, const unsigned char *near, int h, int w,
          float length, float *out) {
  for (int y0 = 0; y0 < h; y0++)
    for (int x0 = 0; x0 < w; x0++) {
      int k = y0 * w + x0;
      if (!near[k]) { out[k] = a[k]; continue; }
      float sum = a[k], weight = 1, s = length * coherence[k] + .5f;
      s = 2 * s * s;
      for (int way = 1; way >= -1; way -= 2) {     /* forwards, then backwards along the stroke */
        float x = x0, y = y0, px = way * tx[k], py = way * ty[k];
        for (int i = 1; i < 12; i++) {
          float g = expf(-4.f * i * i / s);
          if (g < 1e-4f) break;
          x += 2 * px;
          y += 2 * py;
          float qx = sample(tx, h, w, x, y), qy = sample(ty, h, w, x, y);
          float sign = qx * px + qy * py < 0 ? -1 : 1, n = hypotf(qx, qy) + 1e-6f;
          px = sign * qx / n;
          py = sign * qy / n;
          sum += g * sample(a, h, w, x, y);
          weight += g;
        }
      }
      out[k] = sum / weight;
    }
}
