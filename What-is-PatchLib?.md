PatchLib is a library mod that performs bytecody modifications. It modifies the starsector (and mod) code while the game is running.
This allows for making changes in places that are otherwise not possible. It is most comparable to **Mixins** in minecraft modding and **Harmony** in C# related modding, though simpler and less powerful than both of those libraries.

## How does it work?

It does its work by registering a JavaAgent in the games vmparams. A JavaAgent, unlike normally started java programs, is provided with tools to modify javas code at runtime. PatchLib additionaly uses a library called "ByteBuddy" to make this modification much simpler.

PatchLib has essentially three things it does in the background.

**1.** Scan for `@Patch` and `@Before`/`@After` annotations in jars of enabled mods.  
**2.** Modify the targets defined by a Patch to add a **dispatching** function to the start and the end of the method.  
**3.** Those dispatching functions now delegate work to mods that registered themself for those methods with their patches.  

It does those complicated things in the background, but mods themself can just use PatchLib's API to easily patch things that they want.

## What can i do with it?

Following is a short list of capabilities:

- Execute code before/after a method.
- Replace or modify the return value of a method.
- Replace or modify the parameters passed to a method.
- Skip a methods original code and insert your own.

It is also worth noting that patches dont just target a single method, they match as much as the filter allows.  
A single patch can overwrite a method in everything that implements `BaseHullmod` for example.