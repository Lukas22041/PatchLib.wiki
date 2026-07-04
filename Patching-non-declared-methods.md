You can only patch declared methods on a Java class with PatchLib.  
A declared method is one that the class itself defines, lets take a look at some examples to get a more clear understanding.

Lets say we have a simple patch to ``NavRelay.isApplicableToShip``.  
We just want to make the hullmod never applicable to any ship, ever.

Your first instinct might be to write a patch like this:

```java
@Patch(target = @ClassMatch(type = NavRelay.class))
public class HullmodPatch {

    @After(target = @MethodMatch(methodName = "isApplicableToShip"))
    public static void afterIsApplicableToShip(AfterContext context) {
        context.setReturnValue(false);
    }

}
```

However, you will soon notice that this patch does not work.
This is because, despite inheriting ``isApplicableToShip``from ``BaseHullMod``, ``NavRelay`` does not **declare** ``isApplicableToShip``.
Lets take a look at what ``NavRelay`` looks like:

```java
public class NavRelay extends BaseHullMod {

	private static Map mag = new HashMap();
	static {
		mag.put(HullSize.FRIGATE, 2f);
		mag.put(HullSize.DESTROYER, 3f);
		mag.put(HullSize.CRUISER, 4f);
		mag.put(HullSize.CAPITAL_SHIP, 5f);
	}
	
	public void applyEffectsBeforeShipCreation(HullSize hullSize, MutableShipStatsAPI stats, String id) {
		stats.getDynamic().getMod(Stats.COORDINATED_MANEUVERS_FLAT).modifyFlat(id, (Float) mag.get(hullSize));
	}
	
	public String getDescriptionParam(int index, HullSize hullSize) {
		if (index == 0) return "" + ((Float) mag.get(HullSize.FRIGATE)).intValue() + "%";
		if (index == 1) return "" + ((Float) mag.get(HullSize.DESTROYER)).intValue() + "%";
		if (index == 2) return "" + ((Float) mag.get(HullSize.CRUISER)).intValue() + "%";
		if (index == 3) return "" + ((Float) mag.get(HullSize.CAPITAL_SHIP)).intValue() + "%";
		return null;
	}
}
```

As can be seen, the class does not mention ``isApplicableToShip`` anywhere. So that is the critical destinction. ``isApplicableToShip`` is a method that ``NavRelay`` can call, since it inherits it from ``BaseHullMod``, but it doesnt override it anywhere or declares it itself, so its not a valid patching target. This is because PatchLib can not insert code, where no code exists.  

This means that you can only directly patch a method that:
- Is originaly declared by the class you are targeting.
- The class overrides the method, thus declaring it in its own class body.

## Patching it despite this

There is a relatively easy way around this issue, but it does have its drawbacks.
Instead of patching the method on the class itself, you patch the class the method is inherited from. 
This would look something like this:

```java
@Patch(target = @ClassMatch(type = BaseHullMod.class))
public class HullmodPatch {

    @After(target = @MethodMatch(methodName = "isApplicableToShip"))
    public static void afterIsApplicableToShip(AfterContext context) {
        BaseHullMod self = (BaseHullMod) context.getSelf();
        if (self instanceof NavRelay) {
            context.setReturnValue(false);
        }
    }

}

```

Instead of patching ``NavRelay``, we now patch ``isApplicableToShip`` on ``BaseHullMod`` directly. ``BaseHullMod`` declares that method, so it is a valid target. Within our patch, we now check if the ``self`` value, i.e the hullmod plugin itself, is of the ``NavRelay`` type, and only then, we apply the changes we wanted.

The main issue with this is performance, almost every hullmod* now has to check when calling this method that it is ``NavRelay``, which is an additional computation inserted there. In this case its likely more than fine, since isApplicableToShip isnt called super often, and our inserted logic is simple, but its worth keeping in mind.

> *It is only almost all hullmods, because hullmods that override the method and dont call ``super()`` will actually never call the patched parent method. 
