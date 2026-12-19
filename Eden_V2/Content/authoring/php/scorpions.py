from scorpion import relay, watch, locks


relay([
    "$digits = [9, 4, 3, 8, 0, 2, 6];",
    "$code = 0;",
    "foreach ($digits as $digit) {",
    "    if ($digit % 2 != 0) { continue; }",
    "    if ($digit == 0) { continue; }",
    "    $code = $code * 10 + $digit;",
    "}",
    "echo $code;"
],
    parity=(4, "    if ($digit % 2 == 0) { continue; }", [
        "    if ($digit % 3 == 0) { continue; }",
        "    if ($digit > 4) { continue; }",
        "    if ($digit < 4) { continue; }"]),
    sentinel=(5, "    if ($digit != 0) { continue; }", [
        "    if ($digit == 4) { continue; }",
        "    if ($digit == 2) { continue; }",
        "    if ($digit <= 4) { continue; }"]),
    append=(6, "    $code = $code + $digit;", [
        "    $code = $code * 2 + $digit;",
        "    $code = $code + 10 * $digit;",
        "    $code = $digit;"])
)


watch([
    "$readings = [1, 6, 7, 5, 8, 2, 5, 6, 3, 9];",
    "$position = 0;",
    "$streak = 0;",
    "$best = 0;",
    "$finish = 0;",
    "foreach ($readings as $reading) {",
    "    $position += 1;",
    "    if ($reading >= 5) {",
    "        $streak += 1;",
    "    } else {",
    "        $streak = 0;",
    "    }",
    "    if ($streak > $best) {",
    "        $best = $streak;",
    "        $finish = $position;",
    "    }",
    "}",
    "echo $best * 100 + $finish;"
],
    threshold=(8, "    if ($reading > 5) {", [
        "    if ($reading <= 5) {",
        "    if ($reading == 5) {",
        "    if ($reading != 5) {"]),
    reset=(11, "        $streak = 1;", [
        "        $streak += 1;",
        "        $streak = $best;",
        "        $streak = $reading;"]),
    record=(15, "        $finish = $position - 1;", [
        "        $finish = $position + 1;",
        "        $finish = $streak;",
        "        $finish = $reading;"])
)


locks([
    "$keys = [8, 2, 5, 4, 6, 5, 1, 9];",
    "$pairs = 0;",
    "$total = 0;",
    "for ($i = 0; $i < count($keys); $i++) {",
    "    for ($j = $i + 1; $j < count($keys); $j++) {",
    "        if ($keys[$i] + $keys[$j] == 10) {",
    "            $pairs += 1;",
    "            $total += $keys[$i] * $keys[$j];",
    "        }",
    "    }",
    "}",
    "echo $pairs * 100 + $total;"
],
    partner=(5, "    for ($j = $i; $j < count($keys); $j++) {", [
        "    for ($j = 0; $j < count($keys); $j++) {",
        "    for ($j = $i + 2; $j < count($keys); $j++) {",
        "    for ($j = 1; $j < count($keys); $j++) {"]),
    match=(6, "        if ($keys[$i] + $keys[$j] > 10) {", [
        "        if ($keys[$i] + $keys[$j] < 10) {",
        "        if ($keys[$i] + $keys[$j] != 10) {",
        "        if ($keys[$i] + $keys[$j] >= 10) {"]),
    product=(8, "            $total += $keys[$i] + $keys[$j];", [
        "            $total = $keys[$i] * $keys[$j];",
        "            $total += $keys[$i];",
        "            $total += $keys[$j];"])
)
