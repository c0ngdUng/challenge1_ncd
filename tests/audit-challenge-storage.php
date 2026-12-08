<?php

declare(strict_types=1);

// Read-only acceptance audit. Prints counts/booleans; never filenames or answers.
if (PHP_SAPI !== 'cli') {
    http_response_code(404);
    exit;
}
require dirname(__DIR__).'/app/bootstrap.php';
$rows = query('SELECT storage_key FROM challenges')->fetchAll();
$answers = [];
$onlyOriginalFiles = true;
foreach ($rows as $row) {
    $file = challenge_file($row['storage_key']);
    $answers[] = pathinfo($file, PATHINFO_FILENAME);
    $entries = array_values(array_diff(scandir(dirname($file)), ['.', '..']));
    $onlyOriginalFiles = $onlyOriginalFiles && count($entries) === 1;
}
$databaseHasAnswer = false;
foreach (['users', 'messages', 'assignments', 'submissions', 'challenges', 'login_attempts', 'guess_attempts'] as $table) {
    $serialized = json_encode(query("SELECT * FROM $table")->fetchAll(), JSON_THROW_ON_ERROR);
    foreach ($answers as $answer) {
        $databaseHasAnswer = $databaseHasAnswer || str_contains($serialized, $answer);
    }
}
$columns = query('SHOW COLUMNS FROM challenges')->fetchAll(PDO::FETCH_COLUMN);
$expected = ['id', 'teacher_id', 'title', 'hint', 'storage_key', 'created_at'];
$result = [
    'challenge_count' => count($rows),
    'no_answer_column' => $columns === $expected,
    'no_answer_value_in_database' => ! $databaseHasAnswer,
    'only_original_txt_in_each_challenge_directory' => $onlyOriginalFiles,
];
echo json_encode($result, JSON_PRETTY_PRINT | JSON_THROW_ON_ERROR).PHP_EOL;
exit(in_array(false, $result, true) ? 1 : 0);
