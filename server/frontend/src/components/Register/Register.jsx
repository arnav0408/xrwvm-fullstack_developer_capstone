import React, { useState } from "react";
import Header from "../Header/Header";
import "./Register.css";

function Register() {
    const [form, setForm] = useState({
        firstName: "",
        lastName: "",
        userName: "",
        email: "",
        password: "",
        confirmPassword: ""
    });

    const [message, setMessage] = useState("");

    const handleChange = (e) => {
        setForm({...form, [e.target.name]: e.target.value});
    };

    const register = async (e) => {
        e.preventDefault();

        if (form.password !== form.confirmPassword) {
            setMessage("Passwords do not match.");
            return;
        }

        try {
            const response = await fetch("/djangoapp/register", {
                method: "POST",
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify(form)
            });

            const data = await response.json();

            if (response.ok && data.status === "Authenticated") {
                sessionStorage.setItem("username", data.userName);
                window.location.href = "/";
            } else {
                setMessage(data.message || "Registration failed.");
            }
        } catch (error) {
            setMessage("Unable to connect to the server.");
        }
    };

    return (
        <div>
            <Header />
            <form className="register_container" onSubmit={register}>
                <h1 className="header">Register</h1>

                <div className="inputs">
                    {[
                        ["firstName", "First Name", "text"],
                        ["lastName", "Last Name", "text"],
                        ["userName", "Username", "text"],
                        ["email", "Email", "email"],
                        ["password", "Password", "password"],
                        ["confirmPassword", "Confirm Password", "password"]
                    ].map(([name, label, type]) => (
                        <input
                            key={name}
                            className="input_field"
                            name={name}
                            type={type}
                            placeholder={label}
                            aria-label={label}
                            value={form[name]}
                            onChange={handleChange}
                            required
                        />
                    ))}
                </div>

                <p role="alert" style={{textAlign:"center", color:"darkred"}}>
                    {message}
                </p>

                <div className="submit_panel">
                    <button className="submit" type="submit">
                        Register
                    </button>
                </div>

                <p style={{textAlign:"center"}}>
                    Already registered? <a href="/login">Login</a>
                </p>
            </form>
        </div>
    );
}

export default Register;
