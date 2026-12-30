const $ = id => document.getElementById(id);
const canvas = $("view"), ctx = canvas.getContext("2d");
let points = 0, clock, img;

function showKit() {
  clearInterval(clock);
  $("timer").textContent = "";
  $("help").textContent = $("kit").selectedOptions[0]?.dataset.help || "No kits found. Run schema.sql.";
}
$("kit").onchange = showKit;
showKit();

$("start").onclick = () => {
  clearInterval(clock);
  const end = Date.now() + Number($("kit").selectedOptions[0].dataset.wait) * 1000;
  const tick = () => {
    const left = Math.max(0, Math.ceil((end - Date.now()) / 1000));
    $("timer").textContent = left ? left + " seconds left" : "Time is up. Take the photo now.";
    if (!left) clearInterval(clock);
  };
  clock = setInterval(tick, 500);
  tick();
};

function reset() {
  points = 0;
  $("save").disabled = true;
  canvas.width = img.naturalWidth;
  canvas.height = img.naturalHeight;
  ctx.drawImage(img, 0, 0);
  $("step").textContent = "Tap the reaction colour.";
}

$("photo").onchange = () => {
  const file = $("photo").files[0];
  if (!file) return;
  img = new Image();
  img.onload = reset;
  img.src = URL.createObjectURL(file);
  navigator.geolocation?.getCurrentPosition(p => {
    $("lat").value = p.coords.latitude;
    $("lon").value = p.coords.longitude;
  });
};

canvas.onclick = e => {
  if (points === 2) return reset();
  const box = canvas.getBoundingClientRect();
  const x = (e.clientX - box.left) / box.width, y = (e.clientY - box.top) / box.height;
  const key = points ? "w" : "s";
  $(key + "x").value = x;
  $(key + "y").value = y;
  ctx.lineWidth = canvas.width / 150;
  ctx.strokeStyle = points ? "#0b6e75" : "#f2b705";
  ctx.strokeRect(x * canvas.width - 10, y * canvas.height - 10, 20, 20);
  points++;
  $("step").textContent = points === 1 ? "Now tap the white card." : "Ready. Tap the photo again to redo.";
  $("save").disabled = points < 2;
};
