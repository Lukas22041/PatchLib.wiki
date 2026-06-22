PatchLib is a library mod that performs bytecody modifications. What this means is that it modifies the games code while it is running.
This allows for making changes in places that are otherwise not possible.

It does this by registering a JavaAgent in the games vmparams. A JavaAgent, unlike normally started java programs, is provided with tools to modify javas code at runtime. PatchLib additionaly uses a library called "ByteBuddy" to make this modification much simpler.

PatchLib has essentially three functions steps to it.

**1.** Scan for `@Patch` and `@Before`/_@After_ annotations in jars of enabled mods.  
**2.** Modify the targets defined by @Patch to add a dispatching function to the start and the end of the method.  
**3.** Those dispatching functions now delegate work to mods that registered themself for those methods with their patches.  