[app]
# (str) Title of your application
title = RPS Game

# (str) Package name
package.name = rpsgame

# (str) Package domain (needed for android)
package.domain = org.example

# (str) Source entry point
source.include_exts = py,png,jpg,kv,ico

# (str) Application versioning (method 1)
version = 0.1

# (list) Application requirements
requirements = python3,kivy

# (str) Supported orientation
orientation = landscape

# (int) Android API to use
android.api = 31

# (str) Presplash and icon
icon.filename = %(source.dir)s/icon.png

# (str) Application entry point
# default is main.py

[buildozer]
log_level = 2

# (str) path to build dir
build_dir = ./build
