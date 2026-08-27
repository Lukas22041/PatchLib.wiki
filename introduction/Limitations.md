While PatchLib opens up core modding capabilities, due to some design decisions, there are some limitations to be found.
## Ignored Classes

PatchLib has a list of packages that it ignores. It does this for both performance and stability reasons.  
For example, you can not patch PatchLibs own classes, and you can't patch core java classes. Below you find a list of ignored packages. If you do have a genuine use for one of them, or a specific class in one of them, please create a Github issue for it.

**Ignored Packages:**
- java.
- javax.
- jdk.
- sun.
- com.sun.
- kotlin.
- kotlinx.
- patchlib.
- org.apache.log4j.
- com.azul.
- org.graalvm.
- com.oracle.
- oracle.
- org.codehaus.janino. (Does not block patching janino loaded classes, just janino itself)
- org.codehaus.commons.
- com.intellij.
- org.jetbrains.capture.

## Activation Time

PatchLib can only apply its patches at onApplicationLoad in its own PatchLibModPlugin.
It does load before most other mods due to the "!" at the beginning of its name, which places it early in the load order.

This means that any code before onApplicationLoad will not be patched. For most mods this wont be much of an issue,
but if you were for example planning to patch the loading process, that is not really feasible with PatchLib.

## Performance

The dispatchers that PatchLib installs in to the original code cost some performance due to the Boxing/Unboxing and creation of the context objects. This means that any patch will inherently slightly worsen the performance of a method. 
In most cases this will be fine, but its worth knowing about.

Each patch also very slightly increases loading time. The increase depends on how many classes are targeted by the patch.