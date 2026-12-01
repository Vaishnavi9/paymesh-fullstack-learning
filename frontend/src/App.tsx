import { Route, Routes } from "react-router";
import "./App.css";
import MerchantPaginationPractice from "../practice/MerchantPaginationPractice";
import PaymentFormPractice from "../practice/PaymentFormPractice";

function App() {
  return (
    <div>
      <Routes>
        <Route path="/" element={<MerchantPaginationPractice />} />
        <Route path="/merchants" element={<MerchantPaginationPractice />} />
        <Route path="/payments/new" element={<PaymentFormPractice />} />
      </Routes>
    </div>
  );
}

export default App;
