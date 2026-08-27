Kotlin is another programming language that some people use in place of Java for making Starsector mods.
For those that do, PatchLib works essentialy the same as if used within Java code.

The main difference is that Kotlin handles statics slightly different, so you have to make some adjustments.

```kotlin
@Patch(target = ClassMatch(subtype = BaseHullMod::class))
object KotlinPatch {

    @JvmStatic
    @After(target = MethodMatch(methodName = "addPostDescriptionSection"))
    fun afterPostDescriptionSection(context: AfterContext) {
        var tooltip = context.getArg(0) as TooltipMakerAPI
        tooltip.addPara("Description added by PatchLib!", 0f,
            Misc.getHighlightColor(), Misc.getHighlightColor())
    }

}
```

Instead of using a normal ``class``, you want to use ``object`` as the functions have to be static. Alternatively, a ``companion object`` block also works. Every patch handling method also requires ``@JvmStatic`` annotated on it to make PatchLib able to read the method.

Also note that in kotlin, nested annotations (i.e ``MethodMatch``) do not have an ``@`` in front of them).

[![Screenshot](images/KotlinExample.png)](![Test](https://raw.githubusercontent.com/wiki/Lukas22041/PatchLib/images/KotlinExample.png))