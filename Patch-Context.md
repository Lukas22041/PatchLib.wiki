Patch Context refers to the class provided to every patch that provides tools to work with.  
Every ``@Before`` / ``@After`` / ``@Except`` patch has a corresponding context class:

- ``@Before`` -> ``BeforeContext``
- ``@After`` -> ``AfterContext``
- ``@Except`` -> ``ExceptContext``

You always need to use the correct context type for the patch you are using, otherwise your patch will be skipped.

```java
@Patch()
public class ExamplePatch{
    @Before()
    public static void ExampleMethod(BeforeContext context) {
        
    }
}
```

## Context
Every context shares this base context interface, which has methods that are available to all of them.

***

```java 
Object getSelf();
<T> T getInferredSelf();
```

Those two methods always return the object that the method is currently being executed on.  
``getInferredSelf`` is just a utility method that automatically casts the value. Only use it when you know for sure that the target is valid.

**Note:** If used in an ``@Before`` in a constructor, or when on on a static method, then ``self`` will be null.

***

```java
Object[] getArgs();
Object getArg(int index);
void setArg(int index, Object newValue);
```

Those methods allow retrieving and setting the arguments that the method receives based on their index. If used in @Before, they will be given back to the original method, enabling the replacement of arguments. Other patches that run after yours will also receive them.

***

```java
<T> Ref<T> getArgRef(int index);
```

A utility that wraps the functionality of getArg/setArg in to a typed wrapper.  
``Ref`` is just a wrapper on which you can call ``get()`` and ``set()``

## BeforeContext


## AfterContext


## ExceptContext