const MAX_ZOOM = 8;
const ZOOM_STEP = 1.4;
const clamp = (value, min, max) => Math.max(min, Math.min(max, value));

export function attachPosterViewer(frame, image, { zoomOut, reset, zoomIn }) {
  const pointers = new Map();
  let width = 0, height = 0, fit = 0;
  let zoom = 1, x = 0, y = 0;

  const center = () => ({ x: width / 2, y: height / 2 });
  const offset = (position, size, viewport) => size <= viewport
    ? (viewport - size) / 2
    : clamp(position, viewport - size, 0);

  function draw() {
    if (!fit) return;
    const scale = fit * zoom;
    x = offset(x, image.naturalWidth * scale, width);
    y = offset(y, image.naturalHeight * scale, height);
    image.style.transform = `translate3d(${x}px, ${y}px, 0) scale(${scale})`;
    image.style.visibility = 'visible';
    zoomOut.disabled = zoom <= 1;
    zoomIn.disabled = zoom >= MAX_ZOOM;
    reset.disabled = zoom <= 1;
    frame.classList.toggle('can-pan', zoom > 1);
  }

  function resize() {
    const nextWidth = frame.clientWidth;
    const nextHeight = frame.clientHeight;
    if (!nextWidth || !nextHeight || !image.naturalWidth || !image.naturalHeight) return;
    const nextFit = Math.min(nextWidth / image.naturalWidth, nextHeight / image.naturalHeight);
    // Preserve the image point at the viewport centre when the display changes size.
    x = nextWidth / 2 + (fit ? (x - width / 2) * nextFit / fit : 0);
    y = nextHeight / 2 + (fit ? (y - height / 2) * nextFit / fit : 0);
    width = nextWidth;
    height = nextHeight;
    fit = nextFit;
    draw();
  }

  function zoomAt(value, from, to = from) {
    const next = clamp(value, 1, MAX_ZOOM);
    const ratio = next / zoom;
    x = to.x - (from.x - x) * ratio;
    y = to.y - (from.y - y) * ratio;
    zoom = next;
    draw();
  }

  function point(event) {
    const rect = frame.getBoundingClientRect();
    return { x: event.clientX - rect.left - frame.clientLeft, y: event.clientY - rect.top - frame.clientTop };
  }

  function gesture() {
    const [a, b] = pointers.values();
    if (!b) return { center: a, distance: 1 };
    return { center: { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 },
      distance: Math.max(8, Math.hypot(a.x - b.x, a.y - b.y)) };
  }

  frame.onpointerdown = (event) => {
    if (!fit || event.button !== 0 || pointers.size >= 2) return;
    pointers.set(event.pointerId, point(event));
    frame.setPointerCapture(event.pointerId);
    frame.classList.add('dragging');
  };
  frame.onpointermove = (event) => {
    if (!pointers.has(event.pointerId)) return;
    const before = gesture();
    pointers.set(event.pointerId, point(event));
    const after = gesture();
    zoomAt(zoom * after.distance / before.distance, before.center, after.center);
  };
  frame.onpointerup = frame.onpointercancel = frame.onlostpointercapture = (event) => {
    pointers.delete(event.pointerId);
    if (!pointers.size) frame.classList.remove('dragging');
  };
  frame.onkeydown = (event) => {
    const shift = { ArrowLeft: [48, 0], ArrowRight: [-48, 0], ArrowUp: [0, 48], ArrowDown: [0, -48] }[event.key];
    if (!shift) return;
    event.preventDefault();
    x += shift[0];
    y += shift[1];
    draw();
  };

  zoomOut.onclick = () => zoomAt(zoom / ZOOM_STEP, center());
  reset.onclick = () => zoomAt(1, center());
  zoomIn.onclick = () => zoomAt(zoom * ZOOM_STEP, center());
  zoomOut.disabled = reset.disabled = zoomIn.disabled = true;
  image.addEventListener('load', resize);
  const observer = new ResizeObserver(resize);
  observer.observe(frame);
  resize();
  return () => {
    observer.disconnect();
    image.removeEventListener('load', resize);
  };
}
