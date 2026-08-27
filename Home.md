Welcome to the wiki!  
PatchLib is a library for enabling the modification of Starsector code at runtime.

It uses an annotation-driven API like in the following example

```java
@Patch(target = @ClassMatch(subtype = CampaignClockAPI.class))
public class TestPatch {

    @After(target = @MethodMatch(methodName = "getCycle"))
    public static void afterGetCycle(AfterContext context) {
        context.setReturnValue((int) context.getReturnValue() + 1000);
    }
}
```

This is a simple **patch** which adds additional code to **after** the original code of the getCycle method in starsectors CampaignClock class.
It modifies the return value to increase the real value by 1000, changing the in-game display value.

![Screenshot](https://raw.githubusercontent.com/wiki/Lukas22041/PatchLib/images/PatchLibClockPatch.png)

### Programming Knowledge

This wiki asumes that you have a basic understanding of both Java programming and Starsector modding.
If you are lacking either, it is recommended that you do not use this library, as it is easy to break things unknowingly with it otherwise.

### How to navigate

On the right side, you can find the Navbar with links to all pages. When first getting started, 
you should being with the **Introduction to PatchLib** section and go through each page one by one. 