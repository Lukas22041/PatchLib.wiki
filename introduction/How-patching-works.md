This page describes how the actual patching progress works. You do not need to fully grasp every aspect explained here to make use of the library, 
it purposefully abstracts most of it away from you, but having this understanding may help in better understanding the rest of the library.

### Bytecode

At its core, PatchLib is a Java bytecode modification library. As you should know, java programs do not simply execute the code that you provide in your .java files. 
Those have to be first **compiled** in to a more fitting format. This compilation turns your **java code** in to **java bytecode**, which is usually stored in .class files. 
This bytecode is essentially just a list of instructions that the Java Virtual machine understands how to execute.

[Insert comparison between a call to Global.getSector().getPlayerFleet() raw code and its compiled bytecode]

A semi-distinct feature of Java as a programming language here is that this compilation does not have an optimization step involved. 
This is a key feature that makes bytecode patching possible, as it makes the bytecode instructions very consistent and the same across all platforms.

> Note that this does not imply that java code never gets optimizations applied, it simply happens later down the chain through the Just-in-Time compiler

[Insert mermaid diagram here, showing the different "compilation" steps between raw java code, compiled bytecode and the JIT compilation while running]