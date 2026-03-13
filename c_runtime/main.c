#include <dirent.h>
#include <sqlite3.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAX_LINE 65536

static char *dup_trim(const char *s) {
    if (!s) {
        return NULL;
    }
    while (*s == ' ' || *s == '\t') {
        s++;
    }
    size_t len = strlen(s);
    while (len > 0 && (s[len - 1] == ' ' || s[len - 1] == '\t' || s[len - 1] == '\n' || s[len - 1] == '\r')) {
        len--;
    }
    char *out = (char *)malloc(len + 1);
    if (!out) {
        return NULL;
    }
    memcpy(out, s, len);
    out[len] = '\0';
    return out;
}

static char *quote_ident(const char *ident) {
    size_t len = strlen(ident);
    size_t extra = 0;
    for (size_t i = 0; i < len; i++) {
        if (ident[i] == '"') {
            extra++;
        }
    }
    char *out = (char *)malloc(len + extra + 3);
    if (!out) {
        return NULL;
    }
    char *p = out;
    *p++ = '"';
    for (size_t i = 0; i < len; i++) {
        if (ident[i] == '"') {
            *p++ = '"';
        }
        *p++ = ident[i];
    }
    *p++ = '"';
    *p = '\0';
    return out;
}

static int split_line(char *line, char delimiter, char ***out_fields, int *out_count) {
    int cap = 16;
    int count = 0;
    char **fields = (char **)malloc(sizeof(char *) * cap);
    if (!fields) {
        return 0;
    }

    char *p = line;
    while (p && *p) {
        char *next = strchr(p, delimiter);
        if (next) {
            *next = '\0';
        }
        if (count >= cap) {
            cap *= 2;
            char **tmp = (char **)realloc(fields, sizeof(char *) * cap);
            if (!tmp) {
                free(fields);
                return 0;
            }
            fields = tmp;
        }
        fields[count++] = p;
        if (!next) {
            break;
        }
        p = next + 1;
    }

    *out_fields = fields;
    *out_count = count;
    return 1;
}

static char detect_delimiter(const char *line) {
    if (strchr(line, ';')) {
        return ';';
    }
    if (strchr(line, ',')) {
        return ',';
    }
    if (strchr(line, '\t')) {
        return '\t';
    }
    return ';';
}

static int create_table(sqlite3 *db, const char *table, char **cols, int col_count) {
    char *quoted_table = quote_ident(table);
    if (!quoted_table) {
        return 0;
    }

    size_t sql_len = 64;
    for (int i = 0; i < col_count; i++) {
        sql_len += strlen(cols[i]) * 2 + 32;
    }
    char *sql = (char *)malloc(sql_len);
    if (!sql) {
        free(quoted_table);
        return 0;
    }

    snprintf(sql, sql_len, "DROP TABLE IF EXISTS %s;", quoted_table);
    if (sqlite3_exec(db, sql, NULL, NULL, NULL) != SQLITE_OK) {
        free(sql);
        free(quoted_table);
        return 0;
    }

    strcpy(sql, "CREATE TABLE ");
    strcat(sql, quoted_table);
    strcat(sql, " (");
    for (int i = 0; i < col_count; i++) {
        char *q = quote_ident(cols[i]);
        if (!q) {
            free(sql);
            free(quoted_table);
            return 0;
        }
        strcat(sql, q);
        strcat(sql, " TEXT");
        if (i < col_count - 1) {
            strcat(sql, ", ");
        }
        free(q);
    }
    strcat(sql, ");");

    int rc = sqlite3_exec(db, sql, NULL, NULL, NULL);
    free(sql);
    free(quoted_table);
    return rc == SQLITE_OK;
}

static sqlite3_stmt *prepare_insert(sqlite3 *db, const char *table, char **cols, int col_count) {
    char *qtable = quote_ident(table);
    if (!qtable) {
        return NULL;
    }

    size_t sql_len = 64;
    for (int i = 0; i < col_count; i++) {
        sql_len += strlen(cols[i]) * 2 + 8;
    }
    char *sql = (char *)malloc(sql_len);
    if (!sql) {
        free(qtable);
        return NULL;
    }

    strcpy(sql, "INSERT INTO ");
    strcat(sql, qtable);
    strcat(sql, " (");
    for (int i = 0; i < col_count; i++) {
        char *q = quote_ident(cols[i]);
        if (!q) {
            free(sql);
            free(qtable);
            return NULL;
        }
        strcat(sql, q);
        if (i < col_count - 1) {
            strcat(sql, ",");
        }
        free(q);
    }
    strcat(sql, ") VALUES (");
    for (int i = 0; i < col_count; i++) {
        strcat(sql, "?");
        if (i < col_count - 1) {
            strcat(sql, ",");
        }
    }
    strcat(sql, ");");

    sqlite3_stmt *stmt = NULL;
    if (sqlite3_prepare_v2(db, sql, -1, &stmt, NULL) != SQLITE_OK) {
        stmt = NULL;
    }
    free(sql);
    free(qtable);
    return stmt;
}

static int load_csv(sqlite3 *db, const char *path, const char *table) {
    FILE *fp = fopen(path, "r");
    if (!fp) {
        fprintf(stderr, "Cannot open CSV: %s\n", path);
        return 0;
    }

    char line[MAX_LINE];
    if (!fgets(line, sizeof(line), fp)) {
        fclose(fp);
        return 0;
    }

    if ((unsigned char)line[0] == 0xEF &&
        (unsigned char)line[1] == 0xBB &&
        (unsigned char)line[2] == 0xBF) {
        memmove(line, line + 3, strlen(line + 3) + 1);
    }

    char delimiter = detect_delimiter(line);
    char *header = dup_trim(line);
    if (!header) {
        fclose(fp);
        return 0;
    }

    char **cols = NULL;
    int col_count = 0;
    if (!split_line(header, delimiter, &cols, &col_count)) {
        free(header);
        fclose(fp);
        return 0;
    }
    for (int i = 0; i < col_count; i++) {
        char *tmp = dup_trim(cols[i]);
        if (!tmp) {
            free(header);
            free(cols);
            fclose(fp);
            return 0;
        }
        cols[i] = tmp;
    }

    if (!create_table(db, table, cols, col_count)) {
        fprintf(stderr, "Failed to create table: %s\n", table);
        goto cleanup;
    }

    sqlite3_stmt *stmt = prepare_insert(db, table, cols, col_count);
    if (!stmt) {
        fprintf(stderr, "Failed to prepare insert for: %s\n", table);
        goto cleanup;
    }

    sqlite3_exec(db, "BEGIN;", NULL, NULL, NULL);
    while (fgets(line, sizeof(line), fp)) {
        char *row = dup_trim(line);
        if (!row) {
            continue;
        }
        char **fields = NULL;
        int field_count = 0;
        if (!split_line(row, delimiter, &fields, &field_count)) {
            free(row);
            continue;
        }
        sqlite3_reset(stmt);
        for (int i = 0; i < col_count; i++) {
            const char *val = (i < field_count) ? fields[i] : "";
            if (val && *val) {
                sqlite3_bind_text(stmt, i + 1, val, -1, SQLITE_TRANSIENT);
            } else {
                sqlite3_bind_null(stmt, i + 1);
            }
        }
        if (sqlite3_step(stmt) != SQLITE_DONE) {
            fprintf(stderr, "Insert failed for table %s\n", table);
        }
        free(fields);
        free(row);
    }
    sqlite3_exec(db, "COMMIT;", NULL, NULL, NULL);
    sqlite3_finalize(stmt);

cleanup:
    for (int i = 0; i < col_count; i++) {
        free(cols[i]);
    }
    free(cols);
    free(header);
    fclose(fp);
    return 1;
}

static int compare_names(const void *a, const void *b) {
    const char *na = *(const char **)a;
    const char *nb = *(const char **)b;
    return strcmp(na, nb);
}

static int run_query(sqlite3 *db) {
    const char *sql =
        "SELECT c.имя, SUM(o.total_price) AS total_amount "
        "FROM customer c "
        "JOIN orders o ON c.customer_id = o.customer_id "
        "GROUP BY c.customer_id "
        "ORDER BY total_amount DESC "
        "LIMIT 5;";

    sqlite3_stmt *stmt = NULL;
    if (sqlite3_prepare_v2(db, sql, -1, &stmt, NULL) != SQLITE_OK) {
        fprintf(stderr, "Query prepare failed.\n");
        return 0;
    }
    printf("Top 5 customers by revenue:\n");
    while (sqlite3_step(stmt) == SQLITE_ROW) {
        const unsigned char *name = sqlite3_column_text(stmt, 0);
        int total = sqlite3_column_int(stmt, 1);
        printf("%s | %d\n", name ? (const char *)name : "NULL", total);
    }
    sqlite3_finalize(stmt);
    return 1;
}

int main(void) {
    const char *data_dir = "data/raw";
    const char *db_path = "database/irdba_c.sqlite";

    DIR *dir = opendir(data_dir);
    if (!dir) {
        fprintf(stderr, "Cannot open data directory: %s\n", data_dir);
        return 1;
    }

    sqlite3 *db = NULL;
    if (sqlite3_open(db_path, &db) != SQLITE_OK) {
        fprintf(stderr, "Cannot open database: %s\n", sqlite3_errmsg(db));
        closedir(dir);
        return 1;
    }

    struct dirent *entry;
    char *files[256];
    int file_count = 0;

    while ((entry = readdir(dir)) != NULL) {
        const char *name = entry->d_name;
        size_t len = strlen(name);
        if (len > 4 && strcmp(name + len - 4, ".csv") == 0) {
            if (file_count < 256) {
                files[file_count++] = strdup(name);
            }
        }
    }
    closedir(dir);
    qsort(files, file_count, sizeof(char *), compare_names);

    for (int i = 0; i < file_count; i++) {
        char path[512];
        snprintf(path, sizeof(path), "%s/%s", data_dir, files[i]);
        char table[256];
        strncpy(table, files[i], sizeof(table) - 1);
        table[sizeof(table) - 1] = '\0';
        char *dot = strrchr(table, '.');
        if (dot) {
            *dot = '\0';
        }
        printf("Loading %s -> %s\n", path, table);
        if (!load_csv(db, path, table)) {
            fprintf(stderr, "Failed to load %s\n", path);
        }
        free(files[i]);
    }

    printf("Database created at %s\n", db_path);
    run_query(db);

    sqlite3_close(db);
    return 0;
}
