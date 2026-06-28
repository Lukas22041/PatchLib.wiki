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

If you instead used [Wisps Intellij Template](https://github.com/wispborne/Starsector-IntelliJ-Template) you want to click on ``File -> Project Structure -> Libraries -> starfarer.api`` and use the ``+`` button to add ``PatchLibAPI.jar`` from its folder.

<img src="https://github.com/Lukas22041/PatchLib/blob/master/wiki/PatchLib_Install_IntelliJ.png" alt="IntelliJ setup" width="900">

## Terminology

- **Annotation**: Annotations add metadata to Java classes, methods and fields. They always start with an ``@``.
- **Patch**: A java class with the ``@Patch`` annotation, which sets the target of what class will be patched.
- **Patch Handler**: A method in a patch with a ``@Before`` / ``@After`` / ``@Exception`` annotation, which inserts code in to target methods.
- **Static method**: A static method is a method in java with the ``static`` keyword, that can be called without an instance of the class it is part of.

## Creating a Patch

To start your first patch, you want to create a new class and annotate it with ``@Patch``. PatchLib will scan every class in your mod for the ``@Patch`` annotation. As such you can place it anywhere in your ``src`` folder code as you want. To keep things clean, it is a good idea to put your patches in to a ``patches`` package. You could have one folder with all your packages, or have multiple based on the patches domain (i.e ``hullmods.patches`` for patches that target hullmods).  

The name of your patch class should also be evocative of what it is doing. The more specific the better, as it will show up in the games log, which can make debugging a lot easier.  

```java
package yourModID.patches;

import patchlib.api.patch.Patch;

@Patch
public class HullmodPatch {

}
```

The code above is a patch that PatchLib would be able to find during a scan, though since there are no patch handlers yet, it will not do anything yet.
One worthwhile detail is that currently, this **patch targets every class** in the game. By default, Patches and Patch Handlers target everything unfiltered, it is your job to narrow it down. You can do so by passing in parameters to the ``@Patch`` annotation.  

One of the filters that you will use the most is ``targetClass`` and ``targetClassName``. Is the filter that narrows things down the most, by simply declaring which class you want to patch.

```java
//Directly reference the class.
@Patch(targetClass = PhaseAnchor.class)
public class PhaseAnchorPatch {

}

//Vanilla classes that are in the games "data" folder can not be refered to by a class reference,
//you have to write down their package + class name.
@Patch(targetClassName = "data.hullmods.HardenedShieldEmitter")
public class HardenedShieldsPatch {

}
```

Another filter that you will most likely come to use is ``targetSubtype`` and ``targetSubtypeName``. They filter down to everything that is a subtype, i.e, extends/implements, the mentioned class. For the example we are going with, we will use this exact filter to target every class that extends BaseHullmod.

```java
@Patch(targetSubtype = BaseHullMod.class)
public class HullmodPatch {

}
```

> Patches can have multiple filters. This is not quite relevant to use on your average API class, but can be useful when working with the games obfuscated code. If you have multiple filters, they **AND** together, meaning that all conditions need to pass for a class to be matched.

## Patching Methods

Now, our HullmodPatch class knows what its target is, but we want to be able to do something with it.  
For this, we can declare patch handlers. A patch handler is a static method that has one of the following annotations:

- ``@Before``: A patch handler that runs before a methods original code, can run its own code, modify the arguments the original code will receive, or skip the original code entirely.
- ``@After``: A patch handler that runs after the methods original code, can run its own code and can modify the return value of the original method.
- ``@Except``: A patch handler that runs when the targeted methods throw an Exception, more on it in [[Exception Patching]].