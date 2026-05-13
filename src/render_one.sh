#!/bin/bash
# render_one.sh — generate one 6-second 1080x1920 lookbook video from a product image
# Args: $1=image_url $2=title $3=price $4=output_path
set -euo pipefail

IMG_URL="$1"
TITLE="$2"
PRICE="$3"
OUT="$4"
TMPIMG=$(mktemp --suffix=.jpg)

# 1. Download image (Shopify CDN resize for speed)
curl -sS -L "${IMG_URL%\?*}?width=1080&height=1620&crop=center" -o "$TMPIMG"

# 2. ffmpeg: zoompan (Ken Burns) + dark gradient at bottom + text overlay + brand mark
#    1080×1920 portrait, 30 fps, 6 seconds = 180 frames
ffmpeg -y -loglevel error -loop 1 -i "$TMPIMG" -t 6 \
  -vf "scale=1080:1620:force_original_aspect_ratio=increase,crop=1080:1620,
       pad=1080:1920:0:150:#fdfbf7,
       zoompan=z='min(zoom+0.0012,1.18)':d=180:s=1080x1920:fps=30,
       drawtext=text='LIVOSTYLE':x=(w-text_w)/2:y=80:fontcolor=#1a1a1a:fontsize=42:font='DejaVu Sans':alpha=0.85,
       drawbox=x=0:y=1660:w=1080:h=260:color=#fdfbf7@0.95:t=fill,
       drawtext=text='${TITLE}':x=(w-text_w)/2:y=1700:fontcolor=#1a1a1a:fontsize=44:font='DejaVu Serif':box=0:line_spacing=8,
       drawtext=text='\$${PRICE}':x=(w-text_w)/2:y=1810:fontcolor=#c9a96e:fontsize=58:font='DejaVu Serif',
       drawtext=text='livostyle.com':x=(w-text_w)/2:y=1880:fontcolor=#6b7280:fontsize=24:font='DejaVu Sans'" \
  -c:v libx264 -pix_fmt yuv420p -preset fast -crf 23 -movflags +faststart "$OUT"

rm -f "$TMPIMG"
echo "  ✓ $OUT"
