Patch context refers to the classes provided to every patch that provide tools to work with.  
Every patch has a corresponding context class, and they fall in to two groups.

Hooks run inside the method they patch:

- ``@Before`` -> ``BeforeContext``
- ``@After`` -> ``AfterContext``
- ``@Except`` -> ``ExceptContext``

Redirects intercept a single operation inside a method:

- ``@RedirectCall`` -> ``MethodCallContext``
- ``@RedirectNew`` -> ``ConstructorCallContext``
- ``@RedirectFieldRead`` -> ``FieldReadContext``
- ``@RedirectFieldWrite`` -> ``FieldWriteContext``

You always need to use the correct context type for the patch you are using, otherwise your patch will be skipped.

```java
@Patch()
public class ExamplePatch{
    @Before()
    public static void ExampleMethod(BeforeContext context) {
        
    }
}
```

## Contexts

Every context extends ``Context``, and each one inherits everything from the contexts above it in the tree. A ``BeforeContext`` for example also has every method on ``HookContext`` and ``Context``, so anything documented under those is available to it too.

```
Context                    shared by every context
├─ HookContext             shared by the hooks below
│   ├─ BeforeContext       @Before
│   ├─ AfterContext        @After
│   └─ ExceptContext       @Except
├─ MethodCallContext       @RedirectCall
├─ ConstructorCallContext  @RedirectNew
├─ FieldReadContext        @RedirectFieldRead
└─ FieldWriteContext       @RedirectFieldWrite
```

## Context
Every context shares this base context interface, which has methods that are available to all of them.

***

```java 
Object getSelf();
<T> T getInferredSelf();
```

Those two methods always return the object that the method is currently being executed on. ``getInferredSelf`` is just a utility method that automatically casts the value. Only use it when you know for sure that the target is valid.

**Note:** If used in an ``@Before`` in a constructor, or when on a static method, then ``self`` will be null.

***

```java
Object[] getArgs();
Object getArg(int index);
```

``getArgs`` returns the arguments the method received. In hooks, writing to a spot in the array replaces that argument, which is then given to the original method and to any patches that run after yours. In redirects the host method's arguments are read-only.  
``getArg`` returns a single argument by index. You can not replace the argument itself with it, but you can still modify the member variables of the object it returns.

Replacing arguments and the typed wrapper live on the hook contexts, see ``HookContext`` below.

***

```java
PatchData getData();
```

A transient data store for per-instance data. It is not stored in the save, and it is shared across every patch that has access to the instance, so use unique keys and not something generic like ``"target"`` that other mods may also use. Once the instance is garbage collected, its data is too. It throws an IllegalStateException on a static method, or in an ``@Before`` on a constructor, since there is no instance yet.

``PatchData`` has two put functions, ``put`` and ``putWeak``. For most usecases, you should use ``put``.

``putWeak`` is required when the value you are storing is being referenced by the instance you are storing it on. ``put`` would in those cases create a memory leak. A common case for this is UI elements. If for example you created a UI element and attached it as a child to the instance, and then stored it, this would leak as they prevent each other from being garbage collected. ``putWeak`` ensures that this wont happen, but it also means that if nothing else holds your data, it will be garbage collected almost immediately, so it can't be used in other cases.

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

## HookContext
The ``@Before``, ``@After`` and ``@Except`` patches are hooks, and their contexts all extend ``HookContext``. These patches run inside the patched method, so on top of the base context they can replace the method's arguments and share state for the current call.

***

```java
void setArg(int index, Object newValue);
<T> Ref<T> getArgRef(int index);
```

``setArg`` writes a new value to an argument by index. Changing an argument in an ``@Before`` means the original method runs with the modified value.  
``getArgRef`` wraps that get/set behaviour in to a typed wrapper. ``Ref`` is just a wrapper on which you can call ``get()`` and ``set()``.

***

```java
boolean isSkipOriginal();
```

Returns true when an ``@Before`` patch skipped the original method.

***

```java
void setLocal(String key, Object value);
<T> T getLocal(String key);
```

Stores a value for the duration of the current method call, shared with all before/after/except patches on that same call. Unlike ``getData``, which lives as long as the instance, these values only last until the call returns. A common use is handing a value from an ``@Before`` to the matching ``@After``.

***

```java
boolean isMostDerivedCall();
```

Returns true when the running method is the instance's most derived implementation of that method. It is also true on static methods and when there is no instance. This matters when you target with ``subtype``, since that patches both the derived method and the inherited one. If the derived method calls ``super()``, your patch runs on both and fires more than once on the same object, so checking this lets you keep it to a single run.

## BeforeContext

```java
void skipOriginal(Object returnValue);
```

This method will force a skip of the original methods code. Because of this, when that method has a return value, you need to provide it in that methods place. If the method is ``void``, then you can just pass ``null``. It has no effect on constructors.

## AfterContext

```java
Object getReturnValue();
<T> T getInferredReturnValue();
void setReturnValue(Object newReturnValue);
```

Methods for retrieving and setting the return value. ``getInferredReturnValue`` is a utility method that automatically casts the value.  
Patches inherit the last return value that was set, so if multiple patches work on one method, it always receives the latest return value.

## ExceptContext

```java
Throwable getThrown();
void replaceThrown(Throwable newThrown);
void suppressException(Object returnValue);
boolean isSuppressed();
```

Methods for reading and manipulating a thrown exception. ``getThrown`` can be null if another patch already suppressed the exception, and it can be another patches replaced exception. ``replaceThrown`` swaps the exception for your own. ``suppressException`` stops the exception and returns a value in its place, use ``null`` for void methods. ``isSuppressed`` checks if another patch already suppressed it.

## Redirect contexts

Redirects do not wrap the whole method. Instead they intercept a single operation inside a host method, like one method call or one field access. The inherited base context methods (``getSelf``, ``getArgs``, the reflection utilities and so on) refer to that host method, while the methods listed under each context refer to the intercepted operation.

When several mods redirect the same operation they nest as layers, with the lowest priority on the outside. Each layer either passes down to the next layer, ending at the real operation, or never does so to short circuit it. The methods for passing down and for setting the result are described per context below.

## MethodCallContext
Context for a ``@RedirectCall``, which intercepts a method call inside the host method.

```java
Object[] getCallArgs();
Object getCallArg(int index);
void setCallArg(int index, Object newValue);
<T> Ref<T> getCallArgRef(int index);
```

The arguments passed to the intercepted call. Writing to the array, using ``setCallArg``, or setting through ``getCallArgRef`` all change what the call receives.

***

```java
Object getCallReceiver();
<T> T getInferredCallReceiver();
```

The instance the call is made on. Both are null for a static call, and ``getInferredCallReceiver`` automatically casts the value.

***

```java
Object call();
Object call(Object... args);
void setResult(Object result);
```

``call`` runs the next layer down, or the original call if this is the innermost layer, and returns its result. The no argument version uses the current call arguments, the other uses the ones you pass. Calling it does not by itself become this layers result, you set that with ``setResult``. ``setResult`` must be set when the call returns a value.

## ConstructorCallContext
Context for a ``@RedirectNew``, which intercepts a constructor call inside the host method.

```java
Object[] getCallArgs();
Object getCallArg(int index);
void setCallArg(int index, Object newValue);
<T> Ref<T> getCallArgRef(int index);
```

The arguments passed to the intercepted construction, read and written the same way as on a redirected call.

***

```java
Object call();
Object call(Object... args);
void setResult(Object result);
```

``call`` runs the next layer down, or the real construction if this is the innermost layer, and returns the new instance. ``setResult`` sets the instance this layer yields in its place, and it must be of the constructed type or a subtype.

## FieldReadContext
Context for a ``@RedirectFieldRead``, which intercepts a field read inside the host method.

```java
Object getFieldOwner();
<T> T getInferredFieldOwner();
```

The instance whose field is read. Both are null for a static field, and ``getInferredFieldOwner`` automatically casts the value.

***

```java
Object read();
void setResult(Object result);
```

``read`` reads the field at the next layer down, or the original field if this is the innermost layer, and returns the value. ``setResult`` sets the value the read yields to the host method, and it must be set.

## FieldWriteContext
Context for a ``@RedirectFieldWrite``, which intercepts a field write inside the host method.

```java
Object getFieldOwner();
<T> T getInferredFieldOwner();
```

The instance whose field is written. Both are null for a static field, and ``getInferredFieldOwner`` automatically casts the value.

***

```java
Object getValue();
<T> T getInferredValue();
void setValue(Object value);
<T> Ref<T> getValueRef();
```

The value being written to the field. You can read it, replace it with ``setValue``, or use ``getValueRef`` for a typed wrapper. ``getInferredValue`` automatically casts the value.

***

```java
void write();
void write(Object value);
```

``write`` performs the write at the next layer down, or the original write if this is the innermost layer. The no argument version uses the current value, the other stores the one you pass. Skip the write entirely by never calling it.
