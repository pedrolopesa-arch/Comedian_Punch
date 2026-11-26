import glob
import os
import zipfile
import cv2
import numpy as np
from PIL import Image

# 1. Localiza a imagem na pasta atual ou usa o nome esperado
nome_esperado = 'image_c6531e.jpg'
if os.path.exists(nome_esperado):
    caminho_imagem = nome_esperado
else:
    candidatos = [
        f for f in glob.glob('*')
        if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))
        and not f.startswith('sprite_')
        and not f.startswith('image_ba1402')
    ]
    if not candidatos:
        raise FileNotFoundError("Imagem não encontrada na pasta atual.")
    candidatos.sort(key=os.path.getmtime, reverse=True)
    caminho_imagem = candidatos[0]

img = Image.open(caminho_imagem).convert('RGBA')
arr = np.array(img)
h, w, _ = arr.shape
rgb = arr[:, :, :3].astype(np.int16)

# 2. Isola o fundo preto exterior por flood-fill a partir das bordas da imagem
sat = rgb.max(axis=2) - rgb.min(axis=2)
is_black = (rgb.max(axis=2) <= 22) & (sat <= 16)

bg_u8 = is_black.astype(np.uint8)
mask = np.zeros((h + 2, w + 2), np.uint8)

for x in range(w):
    if bg_u8[0, x] == 1:
        cv2.floodFill(bg_u8, mask, (x, 0), 2)
    if bg_u8[h - 1, x] == 1:
        cv2.floodFill(bg_u8, mask, (x, h - 1), 2)
for y in range(h):
    if bg_u8[y, 0] == 1:
        cv2.floodFill(bg_u8, mask, (0, y), 2)
    if bg_u8[y, w - 1] == 1:
        cv2.floodFill(bg_u8, mask, (w - 1, y), 2)

# Remove ruídos minúsculos (< 12 px) preservando traços de impacto e contornos
fg_raw = (bg_u8 != 2).astype(np.uint8)
num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(fg_raw)
fg_clean = np.zeros_like(fg_raw)
for i in range(1, num_labels):
    if stats[i, cv2.CC_STAT_AREA] >= 12:
        fg_clean[labels == i] = 1

# 3. Encontra os 5 espaços vazios internos entre os 6 quadros e corta no centro
num_sprites = 6
col_sum = np.sum(fg_clean, axis=0)
zero_cols = np.where(col_sum == 0)[0]
grupos_vazios = [
    g for g in np.split(zero_cols, np.where(np.diff(zero_cols) > 1)[0] + 1)
    if len(g) >= 2
]

vaos_internos = [
    g for g in grupos_vazios
    if g[0] > 10 and g[-1] < (w - 10)
]

if len(vaos_internos) == num_sprites - 1:
    centros = [int(round(np.mean(g))) for g in vaos_internos]
    x_splits = [0] + centros + [w]
else:
    grade_x = [int(round(c * w / num_sprites)) for c in range(num_sprites + 1)]
    cortes_detectados = [int(round(np.mean(g))) for g in vaos_internos]
    cortes_finais = []
    for idx in range(1, num_sprites):
        alvo = grade_x[idx]
        tolerancia = int(round((w / num_sprites) * 0.35))
        proximos = [c for c in cortes_detectados if abs(c - alvo) <= tolerancia]
        cortes_finais.append(
            min(proximos, key=lambda c: abs(c - alvo)) if proximos else alvo
        )
    x_splits = [0] + sorted(cortes_finais) + [w]

pasta_saida = 'sprites_lutador_amarelo_6'
os.makedirs(pasta_saida, exist_ok=True)
arquivos = []

for i in range(num_sprites):
    x0, x1 = x_splits[i], x_splits[i + 1]
    celula = arr[:, x0:x1].copy()
    celula_fg = fg_clean[:, x0:x1]

    celula[celula_fg == 0, 3] = 0

    ys, xs = np.where(celula[:, :, 3] > 0)
    if len(ys) > 0 and len(xs) > 0:
        pad = 3
        by0, by1 = max(0, ys.min() - pad), min(h, ys.max() + pad + 1)
        bx0, bx1 = max(0, xs.min() - pad), min(x1 - x0, xs.max() + pad + 1)
        recorte = Image.fromarray(celula[by0:by1, bx0:bx1])
    else:
        recorte = Image.fromarray(celula)

    nome_arq = os.path.join(pasta_saida, f'reacao_amarelo_{i+1:02d}.png')
    recorte.save(nome_arq)
    arquivos.append(nome_arq)

nome_zip = 'sprites_lutador_amarelo_6.zip'
with zipfile.ZipFile(nome_zip, 'w', zipfile.ZIP_DEFLATED) as zf:
    for arq in arquivos:
        zf.write(arq, os.path.basename(arq))

print(f"Concluído! {len(arquivos)} sprites salvos em '{pasta_saida}' e em '{nome_zip}'.")