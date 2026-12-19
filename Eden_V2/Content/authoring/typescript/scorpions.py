from scorpion import relay, watch, locks


relay([
    "const digits: number[] = [9, 4, 3, 8, 0, 2, 6];",
    "let code: number = 0;",
    "for (const digit of digits) {",
    "    if (digit % 2 != 0) { continue; }",
    "    if (digit == 0) { continue; }",
    "    code = code * 10 + digit;",
    "}",
    "console.log(code);"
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
    "const readings: number[] = [1, 6, 7, 5, 8, 2, 5, 6, 3, 9];",
    "let position: number = 0;",
    "let streak: number = 0;",
    "let best: number = 0;",
    "let finish: number = 0;",
    "for (const reading of readings) {",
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
    "console.log(best * 100 + finish);"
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
    "const keys: number[] = [8, 2, 5, 4, 6, 5, 1, 9];",
    "let pairs: number = 0;",
    "let total: number = 0;",
    "for (let i = 0; i < keys.length; i++) {",
    "    for (let j = i + 1; j < keys.length; j++) {",
    "        if (keys[i] + keys[j] == 10) {",
    "            pairs += 1;",
    "            total += keys[i] * keys[j];",
    "        }",
    "    }",
    "}",
    "console.log(pairs * 100 + total);"
],
    partner=(5, "    for (let j = i; j < keys.length; j++) {", [
        "    for (let j = 0; j < keys.length; j++) {",
        "    for (let j = i + 2; j < keys.length; j++) {",
        "    for (let j = 1; j < keys.length; j++) {"]),
    match=(6, "        if (keys[i] + keys[j] > 10) {", [
        "        if (keys[i] + keys[j] < 10) {",
        "        if (keys[i] + keys[j] != 10) {",
        "        if (keys[i] + keys[j] >= 10) {"]),
    product=(8, "            total += keys[i] + keys[j];", [
        "            total = keys[i] * keys[j];",
        "            total += keys[i];",
        "            total += keys[j];"])
)
