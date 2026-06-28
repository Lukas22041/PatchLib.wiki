Patch context refers to the classes provided to every patch that provides tools to work with.  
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

Those two methods always return the object that the method is currently being executed on. ``getInferredSelf`` is just a utility method that automatically casts the value. Only use it when you know for sure that the target is valid.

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

***

```java
boolean isSkipOriginal();
```

Returns true when an ``@Before`` patch skipped the original method. 

***

```java
PatchData getData();
```

This is a data map where you can store per-instance data in. The data is stored weakly, so once the instance is garbage collected, it will be too.
There is an important piece of information on it, which is that it has two different put functions. ``put`` and ``putWeak``. For most usecases, you should use ``put``.

``putWeak`` is required when the value you are storing is being referenced by the instance you are storing it on. ``put`` would in those cases create a memory leak. A common case for this is UI elements. If for example you created a UI element and attached it as a child to the instance, and then stored it, this would leak as they prevent eachother from being garbage collected. ``putWeak`` ensures that this wont happen, but it also means that if nothing else holds your data, it will be garbage collected almost immediately, so it can't be used in other cases.

***

```java
<T> Ref<T> getField(FieldQuery query);
<T> Ref<T> getField(FieldQuery query, Object instance);
<T> Ref<T> getField(String name);
<T> Ref<T> getField(String name, Object instance);
MethodRef getMethod(MethodQuery query);
MethodRef getMethod(MethodQuery query, Object instance);
MethodRef getMethod(String name);
MethodRef getMethod(String name, Object instance);
boolean hasMethod(MethodQuery query);
boolean hasMethod(MethodQuery query, Object instance);
boolean hasMethod(String name);
boolean hasMethod(String name, Object instance);
boolean hasField(FieldQuery query);
boolean hasField(FieldQuery query, Object instance);
boolean hasField(String name);
boolean hasField(String name, Object instance);
```

Reflection utilities, at their basic they allow you to retrieve and set private/protected variables, and call private/protected methods.
More on them in the [[Reflection]] page.

## BeforeContext

```java
void skipOriginal(Object returnValue);
```

This method will force a skip of the original methods code. Because of this, when that method has a return value, you need to provide it in that methods place. If the method is ``void``, then you can just return ``null``.

## AfterContext

```java
Object getReturnValue();
<T> T getInferredReturnValue();
void setReturnValue(Object newReturnValue);
```

Methods for retrieving and setting the return value.  
Patches inherit the last return value that was set, so if multiple patches work on one method, it always receives the latest return value.

## ExceptContext

```
Throwable getThrown();
void replaceThrown(Throwable newThrown);
void suppressException(Object returnValue);
boolean isSuppressed();
```

Methods for reading and manipulating a thrown Exception.