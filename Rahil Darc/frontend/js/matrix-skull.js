const canvas = document.getElementById("hacker-bg");
const ctx = canvas.getContext("2d");
const rainOnly = canvas.hasAttribute("data-rain-only");

function resizeCanvas() {
    canvas.width = window.innerWidth;
    canvas.height = window.innerHeight;
}
window.addEventListener("resize", resizeCanvas);
resizeCanvas();

const chars = "01RAHIL_DARC<>/{}[]$#@%&*+=~";
const fontSize = 14;
let columns = Math.floor(canvas.width / fontSize);
let drops = Array(columns).fill(1);

const skullArt = [
    "          .ed\"\"\"\" \"\"\"$$$$be.          ",
    "        -\"           ^\"\"**$$$e.       ",
    "      .\"                   '$$$c      ",
    "     /                      \"4$$b     ",
    "    d  3                      $$$$    ",
    "    $  *                   .$$$$$$    ",
    "   .$  ^c           $$$$$e$$$$$$$$.   ",
    "   d$L  4.         4$$$$$$$$$$$$$$b   ",
    "   $$$$b ^ceeeee.  4$$ECL.F*$$$$$$$   ",
    "   $$$$P d$$$$F $ $$$$$$$$$- $$$$$$   ",
    "   3$$$F \"$$$$b   $\"$$$$$$$  $$$$*\"   ",
    "    $$P\"  \"$$b   .$ $$$$$...e$$       ",
    "     *c    ..    $$ 3$$$$$$$$$$eF     ",
    "       %ce\"\"    $$$  $$$$$$$$$$*      ",
    "        *$e.    *** d$$$$$\"L$$        ",
    "         $$$      4J$$$$$% $$$        ",
    "        $\"'$=e....$*$$**$ Poole       ",
    "        $  *=$4.$ L L$ P3$$$F         ",
    "        $   \"%*ebJLzb$e$$$$$b         ",
    "         %..      4$$$$$$$$$$         ",
    "          $$$e   z$$$$$$$$$$%         ",
    "           \"*$c  \"$$$$$$$P\"           ",
    "            .\"\"\"*$$$$$$$$bc           ",
    "         .-\"    .$***$$$\"\"\"*e.        ",
    "       .-\"    .e$\"     \"*$c  ^*b.     ",
    "      [      RAHIL // DARC      ]     "
];

let pulse = 0;

function draw() {
    // Semi-transparent dark overlay for trail effect
    ctx.fillStyle = "rgba(3, 7, 18, 0.14)";
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    // 1. Matrix Rain Layer
    ctx.font = fontSize + "px monospace";
    for (let i = 0; i < drops.length; i++) {
        const text = chars[Math.floor(Math.random() * chars.length)];
        ctx.fillStyle = i % 3 === 0 ? "rgba(70, 152, 255, 0.42)" : "rgba(52, 211, 130, 0.30)";
        ctx.fillText(text, i * fontSize, drops[i] * fontSize);

        if (drops[i] * fontSize > canvas.height && Math.random() > 0.975) {
            drops[i] = 0;
        }
        drops[i]++;
    }

    if (rainOnly) return;

    // 2. Centered Pulsing Hacker Skull Layer
    pulse += 0.04;
    const glowAlpha = 0.24 + Math.sin(pulse) * 0.06;
    const skullFontSize = window.innerWidth < 600 ? 10 : 15;
    ctx.font = `bold ${skullFontSize}px monospace`;
    const skullGold = ctx.createLinearGradient(0, canvas.height * 0.25, 0, canvas.height * 0.75);
    skullGold.addColorStop(0, `rgba(255, 227, 143, ${glowAlpha})`);
    skullGold.addColorStop(0.5, `rgba(240, 184, 68, ${glowAlpha})`);
    skullGold.addColorStop(1, `rgba(188, 115, 36, ${glowAlpha})`);
    ctx.fillStyle = skullGold;
    ctx.shadowColor = "#d78b29";
    ctx.shadowBlur = 12;

    const startY = (canvas.height - skullArt.length * (skullFontSize + 2)) / 2;
    skullArt.forEach((line, index) => {
        const textWidth = ctx.measureText(line).width;
        const startX = (canvas.width - textWidth) / 2;
        ctx.fillText(line, startX, startY + index * (skullFontSize + 2));
    });

    ctx.shadowBlur = 0;
}

setInterval(draw, 45);
