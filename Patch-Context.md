Patch Context refers to the class provided to every patch that provides tools to work with.  
Every ``@Before`` / ``@After`` / ``@Except`` patch has a corresponding context class,

- ``@Before`` -> ``BeforeContext``
- ``@After`` -> ``AfterContext``
- ``@Except`` -> ``ExceptContext``

You always need to use the correct context type for the patch you are using, otherwise your patch will be skipped.

```java
@Patch()
public class HullmodPatch {
    @Before()
    public static void afterIsApplicableToShip(BeforeContext context) {
        
    }
}
```