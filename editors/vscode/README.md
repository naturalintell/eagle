# Eagle in VS Code

Colours for `.law` files. Mistakes, and quotes that are not in the official text, are shown where they are while you type. It runs
`eagle compile` on your computer and sends nothing anywhere.

There is no build step and it is not in a marketplace. Put it where the editor looks for extensions and start the editor again:

```bash
ln -s "$PWD/editors/vscode" ~/.vscode/extensions/naturalintell.eagle-law-0.1.0
```

For Cursor the folder is `~/.cursor/extensions`. If links are not picked up there, make a package with `npx @vscode/vsce package` in this
folder and install it with "Install from VSIX".

The program is looked for in this order: the setting `eagle.program`, a build in the open folder (`.lake/build/bin/eagle`),
`~/.eagle/bin/eagle-law`, `eagle-law` on the PATH. If the open folder has its own `law/`, quotes are looked up in its `sources/`.

A mistake of meaning (an unknown name, money times days) is marked at the provision it is in, not at the word.
