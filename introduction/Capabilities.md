PatchLib has a variety of functionality, but the main aspect it works around is **bytecode modification**. 
Oftentimes when modding Starsector, you may find yourself in a situation where you will think to yourself "If only there was a way to modify this", 
when inevitably starsectors API is not comprehensive enough for what you need.

PatchLib enables exactly this, letting you create patches that modify existing game code. Those changes are applied only while the game runs, and doesnt require modifying the games jar.

The library offers the following ways to modify code:

- Adding code at the start & end of a method.
- Replace or modify the return value of a method.
- Replace or modify the parameters passed to a method.
- Skip a methods original code and insert your own.
- Redirect method calls, field reads, field writes and object construction within a methods body.

With these tools, you can insert code right where you need it. For example, you may want to create your own listeners that starsector doesn't have one yet for, or you want to make a currently hardcoded value be modifiable as a stat.

### Scope

PatchLib can target most game code. This means it can patch both Starsector code, but also code added by mods. This can be useful for more broad patches, like those that should modify all hullmod plugins. Some limitations in scope will be discussed in a later page.

### When not to use it?

Starsector already has a rich API. If something in starsector lets you do something with low resistance, you should use that functionality.
While stable on their own, to many mods with to many massive patches can become an instability problem, so while this is a very powerful tool, you should try to use it well and targeted.



