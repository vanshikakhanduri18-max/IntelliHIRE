import { createBrowserRouter, Navigate, RouterProvider } from "react-router";
import { GuestOnly } from "../auth/GuestOnly";
import { RequireAuth } from "../auth/RequireAuth";
import { AppLayout } from "../components/layout/AppLayout";
import { AuthLayout } from "../components/layout/AuthLayout";
import { LoginPage } from "../features/auth/LoginPage";
import { SignupPage } from "../features/auth/SignupPage";
import { DashboardPage } from "../features/dashboard/DashboardPage";
import { NotFoundPage } from "../features/errors/NotFoundPage";
import { UnexpectedErrorPage } from "../features/errors/UnexpectedErrorPage";
import { HistoryPage } from "../features/history/HistoryPage";
import { InterviewPage } from "../features/interview/InterviewPage";
import { InterviewSetupPage } from "../features/interview-setup/InterviewSetupPage";
import { ProfilePage } from "../features/profile/ProfilePage";
import { paths } from "./paths";

const router = createBrowserRouter([
  {
    errorElement: <UnexpectedErrorPage />,
    children: [
      { path: paths.root, element: <Navigate to={paths.dashboard} replace /> },
      {
        element: <GuestOnly />,
        children: [
          {
            element: <AuthLayout />,
            children: [
              { path: paths.login, element: <LoginPage /> },
              { path: paths.signup, element: <SignupPage /> },
            ],
          },
        ],
      },
      {
        element: <RequireAuth />,
        children: [
          {
            element: <AppLayout />,
            children: [
              { path: paths.dashboard, element: <DashboardPage /> },
              { path: paths.profile, element: <ProfilePage /> },
              { path: paths.history, element: <HistoryPage /> },
              { path: paths.newInterview, element: <InterviewSetupPage /> },
              { path: paths.interviewPattern, element: <InterviewPage /> },
              { path: "*", element: <NotFoundPage /> },
            ],
          },
        ],
      },
    ],
  },
]);

export function AppRouter() {
  return <RouterProvider router={router} />;
}
