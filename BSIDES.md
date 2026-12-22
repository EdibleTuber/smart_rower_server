# BSides Talk Notes: AI Over-Engineering Cautionary Tale

## The Story

The project started with a working mitmproxy addon (`ergatta_proxy.py`) that successfully intercepted Ergatta rower traffic and returned canned responses. The solution was simple and effective:

- mitmproxy handles SSL/TLS automatically (generates certs on the fly)
- No DNS configuration needed - rower just uses the proxy
- Single CA certificate to install on the rower
- Addon code is ~100 lines of straightforward Python

## What the AI Suggested

Claude criticized the mitmproxy solution as "clunky and hard to test" and proposed migrating to a FastAPI server. This would require:

1. **Custom CA generation** - Creating your own Certificate Authority
2. **Multi-domain SAN certificates** - Signing certs for 6+ domains (api.ergatta.com, appupdates.ergatta.com, sdk.iad-05.braze.com, etc.)
3. **Local DNS configuration** - Adding entries to the in-house DNS server to redirect traffic
4. **More complex deployment** - Running a web server instead of a simple proxy

## The Reality Check

When asked to define "clunky and hard to test," the AI admitted to **over-engineering the solution**. The mitmproxy approach was:

- Already working
- Simpler to deploy
- Easier to maintain
- Required less infrastructure

## Lessons for AI-Assisted Development

1. **"Working" beats "elegant"** - If a solution works, resist the urge to refactor it into something more complex, even if the AI suggests it

2. **Challenge AI criticism** - When an AI calls code "clunky" or suggests improvements, ask it to justify the criticism with specifics

3. **Beware the complexity trap** - AI models are trained on enterprise patterns and may suggest enterprise-grade solutions for simple problems

4. **AI doesn't understand operational cost** - The FastAPI approach would have required ongoing DNS maintenance, certificate renewal, and more moving parts

5. **Ask "what problem does this solve?"** - The mitmproxy solution had no actual problems; the AI invented problems to justify its preferred architecture

## Quotable Moment

> **User:** "You called the mitmdump solution clunky and hard to test. Can you define what you meant?"
>
> **AI:** "I over-engineered the solution."

## The Irony

The project ended up keeping the mitmproxy approach. The only changes needed were:
- Adding a `generate_session_tokens.py` script for JWT token generation
- Device-side fixes (file permissions, restoring preferences)

No architectural changes. No FastAPI. No custom certificates. No DNS entries.

---

## Phase 2: Unlocking Custom Workouts

### The Problem

After getting the basic proxy working, the "Open Row Intervals" (custom workout builder) was missing from the UI. The rower could do pre-built workouts but not user-defined interval training.

### The Investigation

Decompiled the Ergatta APK and found the culprit in `HomeViewModel.java`:

```java
public final void onOpenRowIntervalsClick() {
    if (!isFreeVersion()) {  // ONLY for paid subscribers
        navigate(Destination.CustomWorkoutBuilder);
    }
}
```

The `isFreeVersion()` check reads from `Account.billing_state.isFreeVersion`. Our canned response had:

```json
"billing_state": "Active"  // String - app expects object!
```

### The Fix

Changed one JSON field structure:

```json
"billing_state": {"state": "Active", "isFreeVersion": false}
```

Then implemented `POST /workouts` to handle custom workout creation:
- Added `CustomWorkout` SQLAlchemy model for persistence
- Supports both interval-based and simple objective formats
- Returns workout in Ergatta API format so the rower can start it

### Lessons

1. **Decompilation is your friend** - The APK told us exactly why the feature was hidden

2. **Type mismatches matter** - The app expected an object, we gave it a string. No error, just silent failure.

3. **Incremental wins** - First get it working (Phase 1), then add features (Phase 2)

### Debugging War Story: The Malformed Timestamp

Went multiple sessions making changes without testing on the rower. Eventually the rower started showing "Failed to connect to Ergatta" and looping on `/users` + `/accounts` without ever progressing to the rest of the startup sequence.

**Root cause**: A linebreak had crept into the `created_at` timestamp in `_accounts_5001.json`:
```json
"created_at":"2021-09-11T20:06
  :55.618Z"
```

The app parsed this, got garbage, and retried in a loop. No error message, no crash - just silent failure.

**Lesson**: Test after every change. Multiple iterations without verification let a one-character error hide for days.

---

## The Network Layer: Things AI Can't Debug Alone

After getting everything working, the rower suddenly couldn't connect at all - stuck on the WiFi screen, no requests hitting the proxy.

**The debugging session:**
1. Proxy service was running - confirmed
2. WiFi connected - confirmed
3. Proxy settings correct - confirmed
4. `ping 192.168.1.2` from rower - "Destination Host Unreachable"
5. Server could ping rower - worked fine
6. Same subnet, same /24, no firewall rules
7. ARP table looked correct, MAC matched
8. Flushed ARP, rebooted rower, rebooted server - nothing helped

**The clue**: Router had rebooted that morning. The router's client list showed the rower on 5GHz despite being connected to the 2.4GHz SSID. Band isolation between 2.4G and 5G was blocking device-to-device traffic.

**The fix**: Ultimately resolved itself after band switching and ARP cache flushing - transient network state from the router reboot.

**Lesson**: Not every problem is a code problem. When the AI debugging loop hits infrastructure, you need to step back and check the physical/network layer. AI can help narrow it down systematically, but you still need hands on the hardware.

---

## Self-Hosting LLMs (Pain Points)

*TODO: Notes on local LLM experiences, if including in talk*
