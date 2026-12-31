# Goticus
Pure black and red theme for Sublime Text 4 (written for build 4215).

## Install
1. In Sublime Text, choose Preferences > Browse Packages, then go up one folder and open `Installed Packages`.
2. Put `Goticus.sublime-package` there. Keep the file name exactly as it is, because the image paths depend on it.
3. Restart Sublime Text.
4. Open Preferences > Settings and add:

```json
"theme": "Goticus.sublime-theme",
"color_scheme": "Goticus.sublime-color-scheme"
```

## Change colours
Create `Packages/User/Goticus.sublime-theme`:

```json
{ "variables": { "gt_red": "#FF0000", "gt_text": "#FF3030" }, "rules": [] }
```

Editor colours work the same way in `Packages/User/Goticus.sublime-color-scheme`
(for example `"variables": { "red": "#FF0000" }`).
