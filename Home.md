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
It modifies the return value to increase the real value by 1000, changing the ingame display

