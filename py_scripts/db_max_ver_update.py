import os
import re
import sys

###
# Run from the directory with the Zabbix repo.
# Example:
# ~/git/zabbix$ python3 ~/git/zabbix_tools/py_scripts/db_max_ver_update.py

### constants
DB_TYPE_MYSQL        = "MySQL"
DB_TYPE_TIMESCALE    = "TimescaleDB"
DB_TYPE_MARIADB      = "MariaDB"
DB_TYPE_POSTGRESQL   = "PostgreSQL"
DB_TYPE_CLICKHOUSE   = "ClickHouse"
DB_TYPE_ELASTIC      = "Elasticsearch"

### settings
jira    = "ZBXNEXT-10967" # <-- check this!
db_type = DB_TYPE_ELASTIC # <-- check this!
author  = "mprihodko"

# New values to set
# (
#    (1) release branch,
#    (2) feature branch suffix,
#    (3) new_max_ver_commit_msg,
#    (4) new_max_ver_str_h_file,
#    (5) new_max_ver_int_h_file,
# )
if db_type == DB_TYPE_MYSQL:
    pass # TODO: add new implementation
    # new_db_max_version_str_in_commit_msg = "9.7"
    # new_db_max_version_str_in_h_file     = "9.07.x" # this is different for different versions, be careful
    # new_db_max_version_int_in_h_file     = "90799"
elif db_type == DB_TYPE_TIMESCALE:
    versions = (
        ("release/6.0", "6.0", "2.32", "2.32",   "23299"), # <-- check this!
        ("release/7.0", "7.0", "2.32", "2.32",   "23299"), # <-- check this!
        ("release/7.4", "7.4", "2.32", "2.32",   "23299"), # <-- check this!
        ("release/8.0", "8.0", "2.32", "2.32.x", "23299"), # <-- check this!
        ("master",      "8.1", "2.32", "2.32.x", "23299"), # <-- check this!
    )
elif db_type == DB_TYPE_MARIADB:
    versions = (
        ("release/6.0", "6.0", "13.1", "13.01.xx", "130199"), # <-- check this!
        ("release/7.0", "7.0", "13.1", "13.01.xx", "130199"), # <-- check this!
        ("release/7.4", "7.4", "13.1", "13.01.xx", "130199"), # <-- check this!
        ("release/8.0", "8.0", "13.1", "13.1.x",   "130199"), # <-- check this!
        ("master",      "8.1", "13.1", "13.1.x",   "130199"), # <-- check this!
    )
elif db_type == DB_TYPE_POSTGRESQL:
    versions = (
        ("release/6.0", "6.0", "19", "19.x", "199999"), # <-- check this!
        ("release/7.0", "7.0", "19", "19.x", "199999"), # <-- check this!
        ("release/7.4", "7.4", "19", "19.x", "199999"), # <-- check this!
        ("release/8.0", "8.0", "19", "19.x", "199999"), # <-- check this!
        ("master",      "8.1", "19", "19.x", "199999"), # <-- check this!
    )
elif db_type == DB_TYPE_CLICKHOUSE:
    versions = (
        ("release/8.0", "8.0", "26.11", "26.11.x.x", "26011999"), # <-- check this!
        ("master",      "8.1", "26.11", "26.11.x.x", "26011999"), # <-- check this!
    )
elif db_type == DB_TYPE_ELASTIC:
    versions = (
        ("release/8.0", "8.0", "9.6", "9.6.x", "90699"), # <-- check this!
        ("master",      "8.1", "9.6", "9.6.x", "90699"), # <-- check this!
    )
else:
    print(f"Error: unsupported db_type '{db_type}'")
    sys.exit(1)

### functions

def components_get():
    if db_type == DB_TYPE_MYSQL:
        components = 'A......PS.'
    elif db_type == DB_TYPE_TIMESCALE:
        components = 'A.......S.'
    elif db_type == DB_TYPE_MARIADB:
        components = 'A......PS.'
    elif db_type == DB_TYPE_POSTGRESQL:
        components = 'A......PS.'
    elif db_type == DB_TYPE_CLICKHOUSE:
        components = 'A.......S.'
    elif db_type == DB_TYPE_ELASTIC:
        components = 'A.......S.'
    else:
        raise ValueError(f"Error: unsupported db_type '{db_type}'")
    return components

def commit_msg_build(new_ver):
    components = components_get()

    return "{} [{}] updated maximum supported {} version to {}".format(components, jira, db_type, new_ver)

def replace_define_int(content: str, define: str, new_value: int) -> str:
    """
    Replace a numeric value of a #define constant in a C header file content.

    Example:
        new_content = replace_define_int(content, "ZBX_MYSQL_MAX_VERSION", 50750)
        # Returns: C header file content with ZBX_MYSQL_MAX_VERSION replaced.
    """
    return re.sub(
        rf"(#define {define}\s+)\d+",
        rf"\g<1>{new_value}",
        content
    )

def replace_define_str(content: str, define: str, new_value: str) -> str:
    """
    Replace a string value of a #define constant in a C header file content.

    Example:
        new_content = replace_define_str(content, "ZBX_MYSQL_MAX_VERSION_STR", "5.7.50")
        # Returns: C header file content with ZBX_MYSQL_MAX_VERSION_STR replaced.
    """
    return re.sub(
        rf'(#define {define}\s+)"[^"]+"',
        rf'\g<1>"{new_value}"',
        content
    )

def changelog_create(commit_msg):
    components = components_get()

    file_path = "ChangeLog.d/feature/{}".format(jira)
    os.makedirs(os.path.dirname(file_path), exist_ok=True)

    changelog = "{} ({})\n".format(commit_msg, author)

    with open(file_path, "w") as f:
        f.write(changelog)

    os.system("git add {}".format(file_path))

def version_replace(max_ver_str, max_ver_int):
    file_path = "include/zbx_dbversion_constants.h"

    with open(file_path, "r") as f:
        content = f.read()

    if db_type == DB_TYPE_MYSQL:
        content = replace_define_str(content, 'ZBX_MYSQL_MAX_VERSION_STR', max_ver_str)
        content = replace_define_int(content, 'ZBX_MYSQL_MAX_VERSION', max_ver_int)
    elif db_type == DB_TYPE_TIMESCALE:
        content = replace_define_str(content, 'ZBX_TIMESCALE_MAX_VERSION_STR', max_ver_str)
        content = replace_define_int(content, 'ZBX_TIMESCALE_MAX_VERSION', max_ver_int)
    elif db_type == DB_TYPE_MARIADB:
        content = replace_define_str(content, 'ZBX_MARIADB_MAX_VERSION_STR', max_ver_str)
        content = replace_define_int(content, 'ZBX_MARIADB_MAX_VERSION', max_ver_int)
    elif db_type == DB_TYPE_POSTGRESQL:
        content = replace_define_str(content, 'ZBX_POSTGRESQL_MAX_VERSION_STR', max_ver_str)
        content = replace_define_int(content, 'ZBX_POSTGRESQL_MAX_VERSION', max_ver_int)
    elif db_type == DB_TYPE_CLICKHOUSE:
        content = replace_define_str(content, 'ZBX_CLICKHOUSE_MAX_VERSION_STR', max_ver_str)
        content = replace_define_int(content, 'ZBX_CLICKHOUSE_MAX_VERSION', max_ver_int)
    elif db_type == DB_TYPE_ELASTIC:
        content = replace_define_str(content, 'ZBX_ELASTIC_MAX_VERSION_STR', max_ver_str)
        content = replace_define_int(content, 'ZBX_ELASTIC_MAX_VERSION', max_ver_int)
    else:
        raise ValueError(f"Error: unsupported db_type '{db_type}'")

    with open(file_path, "w") as f:
        f.write(content)

    os.system("git add {}".format(file_path))

### program start

os.system("git reset --hard")
os.system("git clean -dfx")
os.system("git fetch")
os.system("git status")

for (
    rel_branch,
    feat_sfx,
    new_ver_commit_msg,
    new_ver_str_h_file,
    new_ver_int_h_file,
) in versions:
    os.system("git checkout {}".format(rel_branch))
    os.system("git pull")
    feat_branch = "feature/{}-{}".format(jira, feat_sfx)
    os.system("git checkout -b {}".format(feat_branch))

    commit_msg = commit_msg_build(new_ver_commit_msg)

    changelog_create(commit_msg)
    version_replace(new_ver_str_h_file, new_ver_int_h_file)

    os.system('git commit -m "{}"'.format(commit_msg))
    os.system('git push --set-upstream origin {}'.format(feat_branch))
