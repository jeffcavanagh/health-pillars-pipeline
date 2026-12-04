{% macro drop_ci_schemas(prefix) %}
    {% set prefix = prefix | upper %}
    {% if not (prefix.startswith('CI_PR_') and prefix[6:].isdigit()) %}
        {{ exceptions.raise_compiler_error("Refusing to drop schemas unless the prefix looks like CI_PR_<number>") }}
    {% endif %}
    {% set schemas = run_query("show schemas in database " ~ target.database) %}
    {% for row in schemas.rows %}
        {% if row[1] == prefix or row[1].startswith(prefix ~ '_') %}
            {% do run_query("drop schema if exists " ~ target.database ~ "." ~ row[1] ~ " cascade") %}
        {% endif %}
    {% endfor %}
{% endmacro %}