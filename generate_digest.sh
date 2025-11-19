#!/bin/bash
# Helper script to generate digest with correct environment
# This ensures FEEDBACK_API_URL comes from .env, not shell

# Clear any shell environment variables that might override .env
unset FEEDBACK_API_URL

# Run the digest generation
python3 src/generate_digest.py

echo ""
echo "✅ Digest generated with Railway URL"
echo "📂 Check output/ directory for the HTML file"
