While PatchLib opens up core modding capabilities a lot there are still some limitations.

## Load Time

PatchLib can only apply its patches at onApplicationLoad in its own PatchLibModPlugin.
It does load before most other mods due to the "!" at the beginning of its name, which places it early in the load order.

This means that any code before onApplicationLoad will not be patched. For most mods this wont be much of an issue, 
but if you were for example planning to patch the loading process, that is not really feasible.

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
- org.codehaus.janino. //Does not block patching janino loaded classes, just janino itself.
- org.codehaus.commons.
- com.intellij.
- org.jetbrains.capture.

## Arbitrary Line Insertion

PatchLib does not currently offer a way to modify specific lines of code in an arbitrary position within a method, just before or after a method executed. While adding this would likely be possible, a current focus of PatchLib is to keep the underlying code simple and easily maintainable, so it has not been considered for now. 

You can achieve similar effects by using an ``@Before`` patch handler to skip the original methods content and replace it with a copy of the original code, with the specific line edited, but this would of course not have the compatibility advantages that inserting code directly would have.

## Performance

PatchLib has to box/unbox primitive values in method arguments and return values, and needs to create its PatchContext class on every patched method (once per execution, no matter how many patches). This means that any method that it patches will inherently get a tiny performance hit. This is usually negligible, but you should keep this impact in mind when patching methods, like an advance(), that is called on thousands of objects.

PatchLib also has a performance impact whenever a class that is patched is loaded, but to mitigate this, PatchLib preloads all vanilla classes during the games load, to avoid stutters mid-session. 