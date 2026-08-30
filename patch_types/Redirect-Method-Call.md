
> This page is about ``@RedirectMethodCall`` redirects specifically. You should ensure to read the general page about [[Redirects]] before it.

The ``@RedirectMethodCall`` annotation is one of the more versatile redirects. As the game primarily uses methods instead of public field accessors, they can be used in a variety of places.

This type of redirect can intercept a method call within a host method. If your target method calls ``Global.getSector().getPlayerFleet()`` in it, then both ``getSector()`` and ``getPlayerFleet``, both are valid intercept targets.

Use cases for this type of redirect include:

- Replacing the input arguments in to a method call
- Replacing the output of a method call
- Running your code right before or after a method call
- Skipping the original logic of the method call

Method call redirects require the ``MethodCallContext`` type for their patch handlers context parameter.

## Context

The method call redirect has the following list of methods provided by its context parameter:

- ``Object call()``: Calls the next redirect layer
- ``Object call(Object... args)``: Calls the next redirect layer, overwrites the passed in args
- ``void setResult(Object result)``: Sets the result value for this layer. If the redirect call has no return type, use ``null``.
- ``Object getCallArg(int index)`` / ``Object[] getCallArgs()``: Retrieve arguments passed down to the redirected method call.
- ``void setCallArg(int index, Object newValue)``: Replace a specific argument from the redirect call, will only be made use of when using the non-arg version of ``.call``.
- ``Object getArg(int index)``: Retrieve arguments passed down to the host method.
- All other methods that are available across all patch types, i.e. ``getData()`` and the reflection utilities.

