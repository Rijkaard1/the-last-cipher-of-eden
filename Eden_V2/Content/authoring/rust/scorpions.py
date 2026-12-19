from scorpion import relay, watch, locks


relay([
    "let digits = [9, 4, 3, 8, 0, 2, 6];",
    "let mut code = 0;",
    "for digit in digits {",
    "    if digit % 2 != 0 { continue; }",
    "    if digit == 0 { continue; }",
    "    code = code * 10 + digit;",
    "}",
    "println!(\"{}\", code);"
],
    parity=(4, "    if digit % 2 == 0 { continue; }", [
        "    if digit % 3 == 0 { continue; }",
        "    if digit > 4 { continue; }",
        "    if digit < 4 { continue; }"]),
    sentinel=(5, "    if digit != 0 { continue; }", [
        "    if digit == 4 { continue; }",
        "    if digit == 2 { continue; }",
        "    if digit <= 4 { continue; }"]),
    append=(6, "    code = code + digit;", [
        "    code = code * 2 + digit;",
        "    code = code + 10 * digit;",
        "    code = digit;"])
)


watch([
    "let readings = [1, 6, 7, 5, 8, 2, 5, 6, 3, 9];",
    "let mut position = 0;",
    "let mut streak = 0;",
    "let mut best = 0;",
    "let mut finish = 0;",
    "for reading in readings {",
    "    position += 1;",
    "    if reading >= 5 {",
    "        streak += 1;",
    "    } else {",
    "        streak = 0;",
    "    }",
    "    if streak > best {",
    "        best = streak;",
    "        finish = position;",
    "    }",
    "}",
    "println!(\"{}\", best * 100 + finish);"
],
    threshold=(8, "    if reading > 5 {", [
        "    if reading <= 5 {",
        "    if reading == 5 {",
        "    if reading != 5 {"]),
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
    "let keys = [8, 2, 5, 4, 6, 5, 1, 9];",
    "let mut pairs = 0;",
    "let mut total = 0;",
    "for i in 0..keys.len() {",
    "    for j in i + 1..keys.len() {",
    "        if keys[i] + keys[j] == 10 {",
    "            pairs += 1;",
    "            total += keys[i] * keys[j];",
    "        }",
    "    }",
    "}",
    "println!(\"{}\", pairs * 100 + total);"
],
    partner=(5, "    for j in i..keys.len() {", [
        "    for j in 0..keys.len() {",
        "    for j in i + 2..keys.len() {",
        "    for j in 1..keys.len() {"]),
    match=(6, "        if keys[i] + keys[j] > 10 {", [
        "        if keys[i] + keys[j] < 10 {",
        "        if keys[i] + keys[j] != 10 {",
        "        if keys[i] + keys[j] >= 10 {"]),
    product=(8, "            total += keys[i] + keys[j];", [
        "            total = keys[i] * keys[j];",
        "            total += keys[i];",
        "            total += keys[j];"])
)
