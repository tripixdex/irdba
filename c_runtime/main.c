#include <stdio.h>
#include <sqlite3.h>

int callback(void *NotUsed, int argc, char **argv, char **azColName) {
    for (int i = 0; i < argc; i++) {
        printf("%s = %s\n", azColName[i], argv[i] ? argv[i] : "NULL");
    }
    printf("\n");
    return 0;
}

int main() {
    sqlite3 *db;
    char *err_msg = 0;

    /* ВАЖНО: путь к БД */
    int rc = sqlite3_open("../database.db", &db);
    if (rc != SQLITE_OK) {
        fprintf(stderr, "Cannot open database: %s\n", sqlite3_errmsg(db));
        return 1;
    }

    printf("Opened database successfully.\n");

    const char *sql =
        "SELECT c.имя, SUM(o.amount) AS total_amount "
        "FROM customer c "
        "JOIN orders o ON c.customer_id = o.customer_id "
        "GROUP BY c.customer_id;";

    rc = sqlite3_exec(db, sql, callback, 0, &err_msg);

    if (rc != SQLITE_OK) {
        fprintf(stderr, "SQL error: %s\n", err_msg);
        sqlite3_free(err_msg);
    } else {
        printf("Query executed successfully.\n");
    }

    sqlite3_close(db);
    return 0;
}
