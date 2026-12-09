import type { FormEvent } from "react";
import { Link } from "react-router";
import { paths } from "../../app/paths";
import { useAuth } from "../../auth/useAuth";
import { Alert } from "../../components/feedback/Alert";
import { Button } from "../../components/ui/Button";
import { TextField } from "../../components/ui/TextField";
import { useApiAction } from "../../hooks/useApiAction";
import { useFormFields } from "../../hooks/useFormFields";

export function LoginPage() {
  const { logIn } = useAuth();
  const { values, bind } = useFormFields({ email: "", password: "" });
  const action = useApiAction();

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    await action.run(() => logIn(values));
  }

  return (
    <form className="stack" onSubmit={handleSubmit} noValidate>
      <h1>Log in</h1>
      <Alert message={action.error?.message} />
      <TextField label="Email" type="email" autoComplete="email" error={action.error?.fieldErrors.email} {...bind("email")} />
      <TextField
        label="Password"
        type="password"
        autoComplete="current-password"
        error={action.error?.fieldErrors.password}
        {...bind("password")}
      />
      <Button type="submit" disabled={action.isRunning}>
        Log in
      </Button>
      <p>
        New here? <Link to={paths.signup}>Create an account</Link>
      </p>
    </form>
  );
}
