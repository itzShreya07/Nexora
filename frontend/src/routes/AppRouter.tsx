import {
  BrowserRouter,
  Routes,
  Route,
} from "react-router-dom";

import Dashboard from "../pages/Dashboard";
import Transactions from "../pages/Transactions"; 
import TransactionDetails
from "../pages/TransactionDetails";

function Placeholder({
  title,
}: {
  title: string;
}) {
  return (
    <h1
      style={{
        padding: "40px",
      }}
    >
      {title}
    </h1>
  );
}

export default function AppRouter() {
  return (
    <BrowserRouter>
      <Routes>
        <Route
          path="/"
          element={<Dashboard />}
        />

        <Route
          path="/dashboard"
          element={<Dashboard />}
        />

        <Route
        path="/transactions"
        element={<Transactions />}
        />

        <Route
          path="/cases"
          element={
            <Placeholder
              title="Cases"
            />
          }
        />

        <Route
          path="/alerts"
          element={
            <Placeholder
              title="Alerts"
            />
          }
        />
        <Route
        path="/transactions/:id"
        element={<TransactionDetails />}
        />
      </Routes>
    </BrowserRouter>
  );
}