from scorpion import relay, watch, locks


relay([
    "std::vector<int> digits = {9, 4, 3, 8, 0, 2, 6};",
    "int code = 0;",
    "for (int digit : digits) {",
    "    if (digit % 2 != 0) { continue; }",
    "    if (digit == 0) { continue; }",
    "    code = code * 10 + digit;",
    "}",
    "std::cout << code;"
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
    "std::vector<int> readings = {1, 6, 7, 5, 8, 2, 5, 6, 3, 9};",
    "int position = 0;",
    "int streak = 0;",
    "int best = 0;",
    "int finish = 0;",
    "for (int reading : readings) {",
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
    "std::cout << best * 100 + finish;"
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
    "std::vector<int> keys = {8, 2, 5, 4, 6, 5, 1, 9};",
    "int pairs = 0;",
    "int total = 0;",
    "for (int i = 0; i < keys.size(); i++) {",
    "    for (int j = i + 1; j < keys.size(); j++) {",
    "        if (keys[i] + keys[j] == 10) {",
    "            pairs += 1;",
    "            total += keys[i] * keys[j];",
    "        }",
    "    }",
    "}",
    "std::cout << pairs * 100 + total;"
],
    partner=(5, "    for (int j = i; j < keys.size(); j++) {", [
        "    for (int j = 0; j < keys.size(); j++) {",
        "    for (int j = i + 2; j < keys.size(); j++) {",
        "    for (int j = 1; j < keys.size(); j++) {"]),
    match=(6, "        if (keys[i] + keys[j] > 10) {", [
        "        if (keys[i] + keys[j] < 10) {",
        "        if (keys[i] + keys[j] != 10) {",
        "        if (keys[i] + keys[j] >= 10) {"]),
    product=(8, "            total += keys[i] + keys[j];", [
        "            total = keys[i] * keys[j];",
        "            total += keys[i];",
        "            total += keys[j];"])
)
