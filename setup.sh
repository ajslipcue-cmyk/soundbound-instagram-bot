#!/bin/bash
set -e

echo "Setting up Sound Bound Souls Instagram Bot..."

python3 -m venv venv
source venv/bin/activate

pip install -r requirements.txt

mkdir -p output assets/fonts

# Optional: download Montserrat for nicer slides
# (bot works without it, falling back to system fonts)
BOLD="assets/fonts/Montserrat-Bold.ttf"
REG="assets/fonts/Montserrat-Regular.ttf"

if [ ! -f "$BOLD" ] || [ ! -f "$REG" ]; then
    echo ""
    echo "To use Montserrat font (recommended), download these files into assets/fonts/:"
    echo "  Montserrat-Bold.ttf"
    echo "  Montserrat-Regular.ttf"
    echo "Available at: fonts.google.com/specimen/Montserrat"
    echo "(The bot will use system fonts if these are absent.)"
fi

if [ ! -f .env ]; then
    cp .env.template .env
    echo ""
    echo "Created .env — fill in your credentials, then run:"
    echo "  source venv/bin/activate && python main.py --now"
else
    echo ""
    echo "Setup complete. Run: source venv/bin/activate && python main.py --now"
fi
