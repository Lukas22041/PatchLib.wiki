
Starsector is a game that has its source code provided, you can find it in ``starfarer.api.zip`` in the games starsector-core folder. 
However, not everything in the game is provided here. This zip contains most of the API interfaces and many implementations of them that modders can work with and take as reference material.

Much of the more internal systems, and also some implementations of certain interfaces, are obfuscated within ``starfarer_obf.jar``. 
You can unzip the jar and inspect its ```.class``` files with a decompiler (IntelliJ has its own decompiler that works).
Obfuscation is when the original code is put through an algorithm that makes the code much more difficult to comprehend and follow.

```java
 public void stopFiring() {
        if (this.ÒÖôo00.oo0000() != OOoO.Ô00000 || this.isInBurst()) {
            this.ÒÖôo00.float.super();
        }
    }
```

This is a method taken from one implementation of ``WeaponAPI`` that can be found in the obfuscated jar. You can see that there are calls to weirdly named methods and fields like ``ÒÖôo00``. Nonsense names that dont show the original name.

## Gray Area

This page will continue discussing the difficulties of working with this code and how to get around them.
However, it has to be noted that this is in fact a gray area, while Alex, the games developer has been supportive of mods working with obfuscated code, it may still violate the games license.

## Difficulties with obfuscated code

The surface issue with obfuscated code is that, of course, it’s obfuscated, and as such difficult to read and understand. This depends on what code you try to read though, as some parts are "less" obfuscated than others, as will be discussed in the section after this one.

The real issue for mod authors is that obfuscated code is not consistent. When the games developer obfuscates the game, they do so for different platforms (Windows, Mac, Linux), 
and each time, for each version and platform, the obfuscators algorithm is not guaranteed to produce the same result.

```java
 //Windows, v0.98a-RC7
 this.ÒÖôo00.float.super();
    
 //Windows, v0.98a-RC8
 this.ÒÖôo00.new.super();

 //Linux, v0.98a-RC7
 this.ooOo.float.float();
```

The example above displays how the same exact line of code (taken from the ``stopFiring`` example) may differ between versions and platforms. 
This is an issue, because when you compile your mod, a hard-reference to it is created. When someone now uses your mod on a slightly different minor version, or other platform, it will cause a crash.

Hard references like those would require creating a release of your mod compiled for each platform separately, and having a release for every single hotfix version of the game. 

The way around this issue is ``Reflection``. Instead of having a compile-time reference to something, you inspect the runtime state and find things based around non-obfuscated identifiers. 

> Note that anything within the method, be that the return types name, the method name or a parameter types name being obfuscated would cause this issue. It’s not just about the method name being obfuscated, but anything that identifies that method.

## Non-obfuscated code in the obfuscated jar

While the game is obfuscated, it is not **fully** obfuscated. If we look back to the earlier ``stopFiring`` method, the method name is still its original and is quite easy to grasp. 
In fact despite the code itself being Unintelligible, the method name still tells us what the method does, and as such we may even deduct what the obfuscated code does. 

This is because there are certain things the obfuscator can not obfuscate without it breaking the function of the code, so those are skipped. These are the two most common cases:

- A class that extends ``DoNotObfuscate``. The game commonly extends this on classes that are saved in to the games save. This is because otherwise, similar to our hard-reference issue, those classes would potentially gain different names between versions, and the save loading could not identify what it has to restore.
- A class that extends an API interface. This is where the earlier ``stopFiring`` example falls under. Any method inherited from an interface can not be obfuscated, and keeps its original name and parameters, as otherwise java would not be able to find what it inherits from.
- Usage of classes that exist in the API. The obfuscated code may refer to things like ``Vector2f``, those types cant be obfuscated since they come from another package, and methods with return types/parmaters like those are stable.

## Patching such code

To patch classes like those, you need to make good use of PatchLib’s matchers. They have the tools that you can use to identify a patch target in a variety of ways. The following code block for example identifies the admin ui panel by the package that it is in, and by the fact that it has a method called ``getAdminData``. It has to do this, as the class name itself is obfuscated.

```java
@Patch(target = @ClassMatch(targetPackage = "com.fs.starfarer.campaign.command",
        methodMatches = { @MethodMatch(methodName = "getAdminData") }
))
class AdminPanelPatch() { }
```

If we for example now also have a method with an obfuscated name and two obfuscated parameters, but a non-obfuscated Vector2f return type, we could target it by matching for a method with 2 parameters and the stable return type.

```java
@After(target = @MethodMatch(parameterCount = 2, returnType = Vector2f.class))
public static void after() { }
```

You should ensure that you only match with the method that you are interested in patching, just a `parameterCount = 2` condition alone could potentially match with much more.

## Risks

Patching the games internals can allow you to do things that would otherwise not be possible, but it is worth noting that unlike the games API, there is no guarantee that things dont change, or dont change dramatically. 
The games developer tries to keep breaking changes to a minimum in the API, but the same cannot be expected for this section of code.