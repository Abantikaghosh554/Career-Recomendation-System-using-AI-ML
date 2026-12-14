
import { BrowserRouter, Routes, Route } from "react-router-dom";

import StudentForm from "./pages/StudentForm";
import Recommendation from "./pages/Recommendation";
import About from "./pages/About";

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<StudentForm />} />
        <Route path="/recommendation" element={<Recommendation />} />
        <Route path="/about" element={<About />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
