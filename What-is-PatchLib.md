PatchLib is a library mod that performs bytecody modifications. It modifies the starsector (and mod) code while the game is running.
This allows for making changes in places that are otherwise not possible. It is most comparable to **Mixins** in minecraft modding and **Harmony** in C# related modding, though simpler and less powerful than both of those libraries.

## How does it work?

It does its work by attaching a JavaAgent. A JavaAgent, unlike a normal java program, is provided with tools to modify javas code at runtime. PatchLib uses a library called "ByteBuddy" to make this modification much simpler.

PatchLib has essentially three things it does in the background.

**1.** Scan for `@Patch` and patch handler annotations in jars of enabled mods.  
**2.** Modify the targets defined by a Patch to add a **dispatching** function to the method.  
**3.** Those dispatching functions now delegate work to mods that registered themself for those methods with their patches.  

It does those complicated things in the background, but mods themself can just use PatchLib's API to easily patch things that they want.

## What can i do with it?

Following is a short list of capabilities:

- Execute code before/after a method.
- Replace or modify the return value of a method.
- Replace or modify the parameters passed to a method.
- Skip a methods original code and insert your own.
- Redirect method calls, field reads, field writes and object construction within a methods body.

It is also worth noting that patches dont just target a single method, they match as much as the filter allows.  
A single patch can overwrite a method in everything that implements `BaseHullmod` for example.

## Why use it?

Starsector is a game that already has a pretty well defined API, but there are still lots of parts of the game that are not easily accessible. In fact, no game could realistically provide interfaces in to all the things that people may want to modify. This library aims to provide just the tools for that, though there are still limits (for example, you can not insert code in the middle of a method).

## When not to use it?

As mentioned, Starsector already has a rich API. If something in starsector lets you do something with low resistance, you should use that functionality. 
While stable on their own, to many mods with to many massive patches can become an instability problem, so while this is a very powerful tool, you should try to use it well.



Test
![Test](/images/FirstPatchExample1.png)