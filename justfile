blender := env_var_or_default("BLENDER", "/Applications/Blender.app/Contents/MacOS/Blender")

# Open the base file with scripts allowed, so Loci Walker loads
run file="loci_base.blend":
    "{{blender}}" --enable-autoexec "{{file}}"

# Regenerate loci_base.blend from scripts/build_base.py
build:
    "{{blender}}" -b --factory-startup --python scripts/build_base.py

# Zip the add-on for Edit > Preferences > Add-ons > Install from Disk
package:
    rm -f loci_walker.zip && cd scripts && zip -rq ../loci_walker.zip loci_walker -x "*/__pycache__/*"

# Build a palace's .blend from palaces/<name>/build.py (e.g. just build-palace garden)
build-palace name:
    "{{blender}}" -b --factory-startup --python palaces/{{name}}/build.py

# Download CC0 textures and models into textures/ and models/, and draw the signs and labels
textures:
    python3 scripts/fetch_assets.py
    python3 scripts/make_decals.py

# Bake and export a palace for the web player (--quick for a preview; see scripts/export_web.py)
export palace="archive" *args="":
    "{{blender}}" -b "{{palace}}.blend" --python scripts/export_web.py -- --palace {{palace}} {{args}}

# Serve the web player on http://localhost:8765/?palace=archive
run-web port="8765":
    python3 scripts/serve_web.py {{port}}
