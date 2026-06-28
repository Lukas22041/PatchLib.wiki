This page will guide you on creating your first patch with PatchLib and introduce some of its concepts.

## Adding PatchLib as a library to your project

To get started, you first have to add PatchLib to your project.
For once, you want to modify your mods ``mod_info.json`` to declare PatchLib as a dependency, this makes the game require users to have PatchLib enabled to use your mod, and prevents crashes when that isnt the case.

```json
"dependencies": [
    {
      "id": "patchlib",
      "name": "! PatchLib !"
    },
  ],
```