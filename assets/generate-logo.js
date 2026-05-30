const sharp = require('sharp');
const fs = require('fs');
const path = require('path');

const assetsDir = path.join(__dirname, 'assets');
fs.mkdirSync(assetsDir, { recursive: true });

// ========== 1. APP ICON 512x512 ==========
async function generate() {
  const iconSvg = `<svg width="512" height="512" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#1e293b"/>
      <stop offset="100%" stop-color="#0f172a"/>
    </linearGradient>
  </defs>
  <rect width="512" height="512" rx="96" fill="url(#bg)"/>
  <circle cx="256" cy="210" r="100" fill="#f59e0b" opacity="0.15"/>
  <circle cx="256" cy="210" r="70" fill="#f59e0b" opacity="0.25"/>
  <g transform="translate(256,220)">
    <ellipse cx="0" cy="0" rx="50" ry="35" fill="#f59e0b"/>
    <ellipse cx="0" cy="-8" rx="35" ry="22" fill="#fbbf24"/>
    <path d="M-10,-25 Q0,-45 10,-25" fill="#f59e0b" stroke="#d97706" stroke-width="2"/>
  </g>
  <text x="256" y="400" text-anchor="middle" font-family="Arial,sans-serif" font-weight="800" font-size="100" fill="#f59e0b">S</text>
</svg>`;

  await sharp(Buffer.from(iconSvg)).png().toFile(path.join(assetsDir, 'icon-512.png'));
  console.log('icon-512.png created');

  await sharp(Buffer.from(iconSvg)).resize(192, 192).png().toFile(path.join(assetsDir, 'icon-192.png'));
  console.log('icon-192.png created');

  // ========== 2. FEATURE GRAPHIC 1024x500 ==========
  const featureSvg = `<svg width="1024" height="500" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="bg2" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#1e293b"/>
      <stop offset="100%" stop-color="#0f172a"/>
    </linearGradient>
  </defs>
  <rect width="1024" height="500" fill="url(#bg2)"/>
  <circle cx="850" cy="400" r="200" fill="#f59e0b" opacity="0.05"/>
  <circle cx="100" cy="100" r="150" fill="#f59e0b" opacity="0.05"/>
  <circle cx="512" cy="250" r="180" fill="#f59e0b" opacity="0.08"/>
  <g transform="translate(130,250)">
    <circle cx="0" cy="0" r="90" fill="#f59e0b" opacity="0.15"/>
    <circle cx="0" cy="0" r="60" fill="#f59e0b" opacity="0.25"/>
    <ellipse cx="0" cy="0" rx="42" ry="30" fill="#f59e0b"/>
    <ellipse cx="0" cy="-6" rx="30" ry="18" fill="#fbbf24"/>
    <path d="M-8,-20 Q0,-38 8,-20" fill="#f59e0b" stroke="#d97706" stroke-width="1.5"/>
  </g>
  <text x="290" y="230" font-family="Arial,sans-serif" font-weight="800" font-size="64" fill="#ffffff">Salgateria</text>
  <text x="290" y="280" font-family="Arial,sans-serif" font-weight="400" font-size="24" fill="#94a3b8">Sistema de Gestao para Salgaterias</text>
  <text x="290" y="330" font-family="Arial,sans-serif" font-weight="400" font-size="16" fill="#cbd5e1">PDV | Vendas | Estoque | Despesas | Funcionarios</text>
  <text x="290" y="360" font-family="Arial,sans-serif" font-weight="400" font-size="16" fill="#cbd5e1">Relatorios | Orcamento | Producao | Ponto</text>
</svg>`;

  await sharp(Buffer.from(featureSvg)).png().toFile(path.join(assetsDir, 'feature-graphic.png'));
  console.log('feature-graphic.png created');
}

generate().catch(console.error);
