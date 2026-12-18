"""Temporary page for routes not built yet. Deleted in part 08b."""

from flask import render_template_string

PAGE = """{% extends "base.html" %}
{% block content %}
<section class="done">
  <h1>{{ title }}</h1>
  <p class="lead">Trang này đang được làm ở phần {{ part }}.</p>
  <a class="btn" href="{{ url_for('main.index') }}">Về trang chủ</a>
</section>
{% endblock %}"""


def todo(title: str, part: str):
    return render_template_string(PAGE, title=title, part=part), 501
