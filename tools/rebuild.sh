#!/bin/bash
PYTHONIOENCODING=utf8 .venv/Scripts/python model/compile.py | grep FAIL; tools/blender-5.3.1-windows-x64/blender.exe -b --factory-startup -P model/blender_build.py -- $1 2>&1 | grep -E 'Error|error|MISSING|line|objects|GLB'; rm -f output/blender/*.blend1
