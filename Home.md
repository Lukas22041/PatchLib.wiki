Welcome to the wiki!  
PatchLib is a library for enabling the modification of Starsector code at runtime.

It uses an annotation-driven API, as in the following example:

```java
@Patch(target = @ClassMatch(subtype = CampaignClockAPI.class))
public class TestPatch {

    @After(target = @MethodMatch(methodName = "getCycle"))
    public static void afterGetCycle(AfterContext context) {
        context.setReturnValue((int) context.getReturnValue() + 1000);
    }
}
```

This is a simple **patch** that adds code **after** the original code of the getCycle method in Starsector's CampaignClock class.
It increases the return value by 1000, changing the in-game display value.

![Screenshot](https://raw.githubusercontent.com/wiki/Lukas22041/PatchLib/images/PatchLibClockPatch.png)

### Programming Knowledge

This wiki assumes that you have a basic understanding of both Java programming and Starsector modding.
If you lack either, it is recommended that you do not use this library, as it is otherwise easy to break things unknowingly.

### How to navigate

On the right side, you can find the navbar with links to all pages. When first getting started,
you should begin with the **Introduction to PatchLib** section and go through each page one by one.
