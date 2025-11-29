from flask import Flask, request, render_template, redirect, url_for, session
from ldap3 import Server, Connection, ALL, SUBTREE
from utils import md5_base64_password, prepare_ldap_filter
from functools import wraps

SECURITY_LEVELS = {
    "low": ["low"],
    "medium": ["medium", "low"],
    "high": ["high", "medium", "low"],
}

def create_routes(app):
    def login_required(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if not session.get("logged_in"):
                return redirect(url_for("index"))
            return f(*args, **kwargs)

        return wrapper

    @app.route("/", methods=["GET"])
    def index():
        if session.get("logged_in"):
            return redirect(url_for("user_panel"))
        return render_template("login.html")

    @app.route("/login", methods=["POST"])
    def login():
        uid = request.form.get("uid")
        password = request.form.get("password")
        if not uid or not password:
            return render_template("login.html", error="Proszę podać login i hasło!")

        userPassword = md5_base64_password(password)
        ldap_filter = prepare_ldap_filter(
            f"(&(uid={uid})(userPassword={userPassword}))"
        )
        dn = "dc=baiim,dc=local"

        try:
            server = Server("ldap://127.0.0.1:389", get_info=ALL)
            conn = Connection(
                server,
                user="cn=user-ro,dc=baiim,dc=local",
                password="zaq!@WSX",
                auto_bind=True,
            )

            success = conn.search(
                search_base=dn,
                search_filter=ldap_filter,
                search_scope=SUBTREE,
                attributes=["cn", "title", "mail", "securityLevel", "givenName", "sn"],
            )

            if not success or len(conn.entries) == 0:
                conn.unbind()
                return render_template(
                    "login.html", error="Nieprawidłowy login lub hasło!"
                )

            entry = conn.entries[0]
            given_name = entry.givenName.value if "givenName" in entry else ""
            surname = entry.sn.value if "sn" in entry else ""
            cn = entry.cn.value if "cn" in entry else ""
            title = entry.title.value if "title" in entry else ""
            mail = entry.mail.value if "mail" in entry else ""
            security_level = (
                entry.securityLevel.value if "securityLevel" in entry else ""
            )
            conn.unbind()

            session["logged_in"] = True
            session["given_name"] = given_name
            session["surname"] = surname
            session["uid"] = uid
            session["cn"] = cn
            session["title"] = title
            session["mail"] = mail
            session["security_level"] = security_level

            return redirect(url_for("user_panel"))

        except Exception as e:
            return render_template("login.html", error=f"Błąd LDAP: {e}")

    @app.route("/user_panel")
    @login_required
    def user_panel():
        return render_template(
            "user_panel.html",
            given_name=session.get("given_name"),
            surname=session.get("surname"),
            mail=session.get("mail"),
            title=session.get("title"),
            security_level=session.get("security_level"),
        )

    @app.route("/logout", methods=["POST"])
    @login_required
    def logout():
        session.clear()
        return redirect(url_for("index"))

    @app.route("/files")
    @login_required
    def documents():
        type = request.args.get("type")

        dn = "ou=Documents,ou=Resources,dc=baiim,dc=local"
        user_level = session.get("security_level", "low")
        allowed_levels = SECURITY_LEVELS.get(user_level, ["low"])
        level_filters = "".join([f"(securityLevel={lvl})" for lvl in allowed_levels])

        ldap_filter = prepare_ldap_filter(f"(&(objectClass={type})(|{level_filters}))")

        try:
            server = Server("ldap://127.0.0.1:389", get_info=ALL)
            conn = Connection(
                server,
                user="cn=user-ro,dc=baiim,dc=local",
                password="zaq!@WSX",
                auto_bind=True,
            )

            success = conn.search(
                search_base=dn,
                search_filter=ldap_filter,
                search_scope=SUBTREE,
                attributes=["cn", "description", "documentLocation", "securityLevel"],
            )

            documents = []
            if success:
                for entry in conn.entries:
                    documents.append(
                        {
                            "name": entry.cn.value,
                            "description": entry.description.value,
                            "location": entry.documentLocation.value,
                            "security_level": entry.securityLevel.value,
                        }
                    )

            conn.unbind()
            return render_template(
                "documents.html",
                given_name=session["given_name"],
                surname=session["surname"],
                documents=documents,
            )

        except Exception as e:
            return render_template(
                "documents.html",
                given_name=session["given_name"],
                surname=session["surname"],
                error=f"Błąd LDAP: {e}",
            )

    @app.route("/resources", methods=["GET"])
    @login_required
    def resources():
        user_level = session.get("security_level", "low")
        allowed_levels = SECURITY_LEVELS.get(user_level, ["low"])

        RESOURCE_OPTIONS = {
            "printer": "Drukarki",
            "computer": "Komputery",
            "folder": "Foldery",
            "user": "Użytkownicy",
            "organizationalUnit": "Jednostki organizacyjne",
        }

        if user_level == "low":
            available_values = ["printer", "computer"]
        elif user_level == "medium":
            available_values = ["printer", "computer", "folder"]
        elif user_level == "high":
            available_values = [
                "printer",
                "computer",
                "folder",
                "user",
                "organizationalUnit",
            ]
        else:
            available_values = ["printer"]

        available_types = [(val, RESOURCE_OPTIONS[val]) for val in available_values]

        selected_type = request.args.get("type")
        resources = []
        error = None

        if selected_type:
            dn = "ou=Resources,dc=baiim,dc=local"
            object_class = {
                "printer": "printer",
                "computer": "computer",
                "folder": "folder",
                "user": "inetOrgPerson",
                "organizationalUnit": "organizationalUnit",
            }.get(selected_type, selected_type)

            ldap_filter = prepare_ldap_filter(f"(objectClass={object_class})")

            try:
                server = Server("ldap://127.0.0.1:389", get_info=ALL)
                conn = Connection(
                    server,
                    user="cn=user-ro,dc=baiim,dc=local",
                    password="zaq!@WSX",
                    auto_bind=True,
                )

                success = conn.search(
                    search_base=dn,
                    search_filter=ldap_filter,
                    search_scope=SUBTREE,
                    attributes=[
                        "printerModel",
                        "description",
                        "printerLocation",
                        "computerHostname",
                        "computerOS",
                        "folderName",
                        "folderPath",
                        "securityLevel",
                        "uid",
                        "givenName",
                        "sn",
                        "title",
                        "ou",
                    ],
                )

                if success:
                    for entry in conn.entries:
                        resources.append(
                            {
                                "printerModel": entry.printerModel.value
                                if "printerModel" in entry
                                else "",
                                "description": entry.description.value
                                if "description" in entry
                                else "",
                                "location": entry.printerLocation.value
                                if "printerLocation" in entry
                                else "",
                                "security_level": entry.securityLevel.value
                                if "securityLevel" in entry
                                else "",
                                "computerHostname": entry.computerHostname.value
                                if "computerHostname" in entry
                                else "",
                                "computerOS": entry.computerOS.value
                                if "computerOS" in entry
                                else "",
                                "folderName": entry.folderName.value
                                if "folderName" in entry
                                else "",
                                "folderPath": entry.folderPath.value
                                if "folderPath" in entry
                                else "",
                                "uid": entry.uid.value if "uid" in entry else "",
                                "givenName": entry.givenName.value
                                if "givenName" in entry
                                else "",
                                "sn": entry.sn.value if "sn" in entry else "",
                                "title": entry.title.value if "title" in entry else "",
                                "ou": entry.ou.value if "ou" in entry else "",
                            }
                        )

                conn.unbind()

            except Exception as e:
                error = f"Błąd LDAP: {e}"

        return render_template(
            "resources.html",
            given_name=session.get("given_name", ""),
            surname=session.get("surname", ""),
            available_types=available_types,
            selected_type=selected_type,
            resources=resources,
            error=error if selected_type else None,
        )