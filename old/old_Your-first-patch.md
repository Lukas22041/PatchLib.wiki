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
- **Patch Handler**: A method in a patch with a ``@Before`` / ``@After`` / ``@Except`` annotation, which inserts code in to target methods.
- **Static method**: A static method is a method in java with the ``static`` keyword, that can be called without an instance of the class it is part of.

## Creating a Patch

To start your first patch, you want to create a new class and annotate it with ``@Patch``. PatchLib will scan every class in your mod for the ``@Patch`` annotation. As such you can place it anywhere in your ``src`` folder code as you want. To keep things clean, it is a good idea to put your patches in to a ``patches`` package. You could have one folder with all your patches, or have multiple based on the patches domain (i.e ``hullmods.patches`` for patches that target hullmods).  

The name of your patch class should also be evocative of what it is doing. The more specific the better, as it will show up in the games log, which can make debugging a lot easier.  

```java
package yourModID.patches;

import patchlib.api.patch.Patch;

@Patch
public class HullmodPatch {

}
```

The code above is a patch that PatchLib would be able to find during a scan, though since there are no patch handlers yet, it will not do anything yet.
One worthwhile detail is that currently, this **patch targets every class** in the game. By default, Patches and Patch Handlers target everything unfiltered, it is your job to narrow it down. You can do so by passing a ``target`` filter to the ``@Patch`` annotation. The class filter is a ``@ClassMatch`` annotation.

One of the filters that you will use the most is ``type`` and ``typeName``. Is the filter that narrows things down the most, by simply declaring which class you want to patch.

```java
//Directly reference the class.
@Patch(target = @ClassMatch(type = PhaseAnchor.class))
public class PhaseAnchorPatch {

}

//Vanilla classes that are in the games "data" folder can not be refered to by a class reference,
//you have to write down their package + class name.
@Patch(target = @ClassMatch(typeName = "data.hullmods.HardenedShieldEmitter"))
public class HardenedShieldsPatch {

}
```

Another filter that you will most likely come to use is ``subtype`` and ``subtypeName``. They filter down to everything that is a subtype, i.e, extends/implements, the mentioned class. For the example we are going with, we will use this exact filter to target every class that extends BaseHullmod.

```java
@Patch(target = @ClassMatch(subtype = BaseHullMod.class))
public class HullmodPatch {

}
```

> Patches can have multiple filters. This is not quite relevant to use on your average API class, but can be useful when working with the games obfuscated code. If you have multiple filters, they **AND** together, meaning that all conditions need to pass for a class to be matched.

## Patching Methods

Now, our HullmodPatch class knows what its target is, but we want to be able to do something with it.  
For this, we can declare patch handlers. A patch handler is a static method with no return value that has one of the following annotations:

- ``@Before``: A patch handler that runs before a methods original code, can run its own code, modify the arguments the original code will receive, or skip the original code entirely.
- ``@After``: A patch handler that runs after the methods original code, can run its own code and can modify the return value of the original method.
- ``@Except``: A patch handler that runs when the targeted methods throw an Exception, more on it in [[Exception Patching]].

To start, lets try making an @After patch handler.

```java
@Patch(target = @ClassMatch(subtype = BaseHullMod.class))
public class HullmodPatch {
    @After(target = @MethodMatch(methodName = "addPostDescriptionSection"))
    public static void afterAddPostDescriptionSection(AfterContext context) {
        System.out.println("Test");
    }
}
```

There are multiple things to note here, the **first** thing is the ``context`` parameter. Every handler requires this parameter (though you can name it whatever you want), otherwise the handler will not run. Importantly, there are three different types that can be given to this parameter, and it has to match the annotation that you are using.

- ``@Before`` -> ``BeforeContext``
- ``@After`` -> ``AfterContext``
- ``@Except`` -> ``ExceptContext``

The context is the way to read and modify information from the original method. So in our case we need the ``AfterContext`` as the parameters type.

The second thing to note is that patch handlers also use filtering to work down the methods that they want to target. Same as ``@Patch``, they target everything by default, so a handler without and specific targeting will match any method in your target classes. The method filter is a ``@MethodMatch`` annotation, and the most common filter you are going to use is ``methodName`` to target a method by it's name.

That alone is sometimes not enough though, many classes have overrides of the same method. In those cases you need to use multiple filters, like in the example below:

```java
@Patch(target = @ClassMatch(subtype = BaseHullMod.class))
public class HullmodPatch {
    @After(target = @MethodMatch(methodName = "isSMod", parameters = { ShipAPI.class }))
    public static void afterIsSMod(AfterContext context) {
        System.out.println("Test");
    }
}


// Code below copied from BaseHullMod to serve as an example

public boolean isSMod(MutableShipStatsAPI stats) {
    if (stats == null || stats.getVariant() == null || spec == null) return false;
    return stats.getVariant().getSMods().contains(spec.getId()) ||
            stats.getVariant().getSModdedBuiltIns().contains(spec.getId());
}
public boolean isSMod(ShipAPI ship) {
    if (ship == null || ship.getVariant() == null || spec == null) return false;
    return ship.getVariant().getSMods().contains(spec.getId()) ||
            ship.getVariant().getSModdedBuiltIns().contains(spec.getId());
}
```

``BaseHullMod`` has two methods with the ``isSMod`` method. Because of this, using just ``methodName`` would target them both, which sometimes you may want, but in many cases you also do not want. For this specific case, it makes sense to also use the ``parameters`` filter to provide an array of the types that the method has. Since filters AND together, only a method that passes both filters will be picked, in this case the one with the ``ShipAPI`` parameter.

## Changing method behaviour

So far we haven't quite done much with our @After patch, so lets get started on doing more interesting things.
For this, we will be making use of utilities provided by the ``context`` parameter.

```java
@Patch(target = @ClassMatch(subtype = BaseHullMod.class))
public class HullmodPatch {
    @After(target = @MethodMatch(methodName = "addPostDescriptionSection"))
    public static void afterAddPostDescriptionSection(AfterContext context) {
        //context.getSelf() gives you the object that the patched method is currently executed on
        BaseHullMod self = (BaseHullMod) context.getSelf();

        //context.getArg provides you access to the arguments the patched method receives, the first arg (0) in this case.
        TooltipMakerAPI tooltip = (TooltipMakerAPI) context.getArg(0);

        //Sometimes, classes have private or protected variables that can normaly not be accessed from the outside
        //context.getField allows accessing a reference to those, that can get/set on.
        Ref<HullModSpecAPI> specRef = context.getField("spec", self);

        tooltip.addPara("Text added by PatchLib on " + specRef.get().getDisplayName(),
                0f, Misc.getHighlightColor(), Misc.getHighlightColor());
    }
}
```

This patch adds extra text to all hullmod tooltips. As can be seen, the ``context`` parameter provides us with the ability to get the instance of what we are patching, the arguments passed to it, and private/protected members that would otherwise not be acquireable from an outside source. 

[[https://github.com/Lukas22041/PatchLib/blob/master/wiki/FirstPatchExample1.png]]

Those utilities are available to all patch types, but one method on ``context`` that is exclusive to ``@After`` patches is the ``getReturnValue`` and ``setReturnValue`` methods. With them you can inspect the values that were returned, modify them or replace them outright. 

```java
@Patch(target = @ClassMatch(subtype = BaseHullMod.class))
public class HullmodPatch {

    @After(target = @MethodMatch(methodName = "isApplicableToShip"))
    public static void afterIsApplicableToShip(AfterContext context) {
        //Get the ship that is passed to the method
        ShipAPI ship = (ShipAPI) context.getArg(0);

        //We dont want the medusa to be able to install any hullmods
        if (ship.getHullSpec().getBaseHullId().equals("medusa")) {
            context.setReturnValue(false);
        }
    }

    @After(target = @MethodMatch(methodName = "getUnapplicableReason"))
    public static void afterGetUnapplicableReason(AfterContext context) {

        //Get the ship that is passed to the method
        ShipAPI ship = (ShipAPI) context.getArg(0);

        //We dont want the medusa to be able to install any hullmods
        if (ship.getHullSpec().getBaseHullId().equals("medusa")) {
            context.setReturnValue("Hullmods can not be installed on the medusa");
        }
    }

}

```

This patch makes the medusa unable to install any hullmod. A pretty nonsensical change, but perhaps you want to create a ship that can not use any hullmods except the few that you whitelist. A patch like this would provide you with the ability to do that. Also note that this example showcases that you can have multiple patch handlers in one patch class.

[[https://github.com/Lukas22041/PatchLib/blob/master/wiki/FirstPatchExample2.png]]

However, patches are not free. There is some performance cost associated with running patches, not to much, but you should keep this in mind. Especially on a patch like this, that would now add additional code to run on every hullmod in the game. You should be careful with your scope, as you could accidentaly introduce performance issues by introducing slow code in to very commonly called methods. 

## Debug Menu

You can press ``CTRL + P`` on the title screen or in the campaign to open the debug menu for PatchLib.  
You can use it to search what classes your patch has actually applied to.

[[https://github.com/Lukas22041/PatchLib/blob/master/wiki/DebugMenu.png]]

This can be very useful to ensure that you aren't accidentaly patching things that you do not want to patch. However, keep in mind that this only displays targets that were already patched. PatchLib only patches classes that already loaded. PatchLib does pre-load all vanilla classes, but some modded classes may only get loaded in the campaign or combat at a later point.

## Mod Patching

To close this specific guide of, it is worth nothing that PatchLib does not just target Starsector classes. It can also patch modded classes. If you use a class target like ``@ClassMatch(subtype = BaseHullMod.class)``, it will not only target Starsectors own hullmods, but also all modded hullmods that extend the plugin. This is often wanted, but you should be aware that patches can be very wide ranged and should consider the after effects of any patch you make.  
