import type { FormEvent } from "react";
import { Link } from "react-router";
import { ErrorCode } from "../../api/apiError";
import { paths } from "../../app/paths";
import { useAuth } from "../../auth/useAuth";
import { Alert } from "../../components/feedback/Alert";
import { Button } from "../../components/ui/Button";
import { TextField } from "../../components/ui/TextField";
import { useApiAction } from "../../hooks/useApiAction";
import { useFormFields } from "../../hooks/useFormFields";

export function SignupPage() {
  const { signUp } = useAuth();
  const { values, bind } = useFormFields({ email: "", password: "", full_name: "" });
  const action = useApiAction();
  const isEmailTaken = action.error?.hasCode(ErrorCode.EMAIL_ALREADY_REGISTERED) ?? false;

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    await action.run(() => signUp(values));
  }

  return (
    <form className="stack" onSubmit={handleSubmit} noValidate>
      <h1>Create your account</h1>
      <Alert message={isEmailTaken ? null : action.error?.message} />
      <TextField
        label="Email"
        type="email"
        autoComplete="email"
        error={isEmailTaken ? action.error?.message : action.error?.fieldErrors.email}
        {...bind("email")}
      />
      <TextField
        label="Password"
        type="password"
        autoComplete="new-password"
        error={action.error?.fieldErrors.password}
        {...bind("password")}
      />
      <TextField
        label="Full name"
        autoComplete="name"
        error={action.error?.fieldErrors.full_name}
        {...bind("full_name")}
      />
      <Button type="submit" disabled={action.isRunning}>
        Sign up
      </Button>
      <p>
        Already have an account? <Link to={paths.login}>Log in</Link>
      </p>
    </form>
  );
}
