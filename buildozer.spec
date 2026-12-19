[app]

title = Android Password Lab
package.name = passwordlab
package.domain = org.example

source.dir = .
source.include_exts = py,kv,png,jpg

version = 1.0

requirements = python3,kivy

orientation = portrait
fullscreen = 0

[buildozer]

log_level = 2

warn_on_root = 0

android.api = 33
android.minapi = 23
android.ndk = 25b

android.archs = arm64-v8a

android.accept_sdk_license = True
