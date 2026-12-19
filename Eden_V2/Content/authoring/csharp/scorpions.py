from scorpion import relay, watch, locks


relay([
    "int[] digits = {9, 4, 3, 8, 0, 2, 6};",
    "int code = 0;",
    "foreach (int digit in digits) {",
    "    if (digit % 2 != 0) { continue; }",
    "    if (digit == 0) { continue; }",
    "    code = code * 10 + digit;",
    "}",
    "Console.WriteLine(code);"
],
    parity=(4, "    if (digit % 2 == 0) { continue; }", [
        "    if (digit % 3 == 0) { continue; }",
        "    if (digit > 4) { continue; }",
        "    if (digit < 4) { continue; }"]),
    sentinel=(5, "    if (digit != 0) { continue; }", [
        "    if (digit == 4) { continue; }",
        "    if (digit == 2) { continue; }",
        "    if (digit <= 4) { continue; }"]),
    append=(6, "    code = code + digit;", [
        "    code = code * 2 + digit;",
        "    code = code + 10 * digit;",
        "    code = digit;"])
)


watch([
    "int[] readings = {1, 6, 7, 5, 8, 2, 5, 6, 3, 9};",
    "int position = 0;",
    "int streak = 0;",
    "int best = 0;",
    "int finish = 0;",
    "foreach (int reading in readings) {",
    "    position += 1;",
    "    if (reading >= 5) {",
    "        streak += 1;",
    "    } else {",
    "        streak = 0;",
    "    }",
    "    if (streak > best) {",
    "        best = streak;",
    "        finish = position;",
    "    }",
    "}",
    "Console.WriteLine(best * 100 + finish);"
],
    threshold=(8, "    if (reading > 5) {", [
        "    if (reading <= 5) {",
        "    if (reading == 5) {",
        "    if (reading != 5) {"]),
    reset=(11, "        streak = 1;", [
        "        streak += 1;",
        "        streak = best;",
        "        streak = reading;"]),
    record=(15, "        finish = position - 1;", [
        "        finish = position + 1;",
        "        finish = streak;",
        "        finish = reading;"])
)


locks([
    "int[] keys = {8, 2, 5, 4, 6, 5, 1, 9};",
    "int pairs = 0;",
    "int total = 0;",
    "for (int i = 0; i < keys.Length; i++) {",
    "    for (int j = i + 1; j < keys.Length; j++) {",
    "        if (keys[i] + keys[j] == 10) {",
    "            pairs += 1;",
    "            total += keys[i] * keys[j];",
    "        }",
    "    }",
    "}",
    "Console.WriteLine(pairs * 100 + total);"
],
    partner=(5, "    for (int j = i; j < keys.Length; j++) {", [
        "    for (int j = 0; j < keys.Length; j++) {",
        "    for (int j = i + 2; j < keys.Length; j++) {",
        "    for (int j = 1; j < keys.Length; j++) {"]),
    match=(6, "        if (keys[i] + keys[j] > 10) {", [
        "        if (keys[i] + keys[j] < 10) {",
        "        if (keys[i] + keys[j] != 10) {",
        "        if (keys[i] + keys[j] >= 10) {"]),
    product=(8, "            total += keys[i] + keys[j];", [
        "            total = keys[i] * keys[j];",
        "            total += keys[i];",
        "            total += keys[j];"])
)
