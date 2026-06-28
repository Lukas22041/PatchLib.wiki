This page will guide you on creating your first patch with PatchLib and introduce some of its concepts.

## Adding PatchLib as a dependency

To get started, you first have to add PatchLib as a dependency to your project.
For once, you want to modify your mods ``mod_info.json`` to declare PatchLib as a dependency, this makes the game require users to have PatchLib enabled to use your mod, and prevents crashes when that isnt the case.

```json
"dependencies": [
    {
      "id": "patchlib",
      "name": "! PatchLib !"
    },
  ],
```

Afterwards, you want to add ``PatchLibAPI.jar`` from ``PatchLib/jars/`` as a reference to your project. Do **not** add the other jars in the same folder. The process for this depends on how your mod is setup. If you used the mod template from [Galatia Academy](https://galatia-academy.dev/wiki/mod-setup) then modify ``modDepencendies`` in your ``build.gradle.kts`` file. 

```kotlin
val modDependencies = listOf(
    "LazyLib.jar", //LazyLib
    "LazyLib-Kotlin.jar",

    "MagicLib.jar", //MagicLib
    "MagicLib-Kotlin.jar",

    "LunaLib.jar", //LunaLib

    "PatchLibAPI.jar", //Add PatchLib here like this

    //Some other common dependencies, uncomment them if you need them.
    //Make sure to note them in mod_info.json as well.

    //"Graphics.jar", //GraphicsLib
    //"ExerelinCore.jar", //Nexerelin
    //"lw_Console.jar", //Console Commands
)
```

If you instead used [Wisps Intellij Template](https://github.com/wispborne/Starsector-IntelliJ-Template) then you want to click on ``File -> Project Structure -> Libraries -> starfarer.api`` and use the ``+`` button to add ``PatchLibAPI.jar`` from its folder.

<img src="https://github.com/Lukas22041/PatchLib/blob/master/wiki/PatchLib_Install_IntelliJ.png" alt="IntelliJ setup" width="900">

## Terminology

- **Annotation**: Annotations add metadata to Java classes, methods and fields. They always startm with an ``@``
- **Patch**: A java class with the ``@Patch`` annotation, which sets the target of what class will be patched.
- **Patch Handler**: A method in a patch with a ``@Before`` / ``@After`` / ``@Exception`` annotation.
- **Static method**: A static method is a method in java with the ``static`` keyword, that can be called without an instance of the class it is part of.

## 