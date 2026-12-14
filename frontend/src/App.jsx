import { useEffect } from "react";
import { BrowserRouter as Router, Routes, Route, useLocation } from "react-router-dom";
import Home from "./pages/Home";
import StudentForm from "./pages/StudentForm";
import Recommendation from "./pages/Recommendation";
import CareerDetails from "./pages/CareerDetails";
import About from "./pages/About";

function ScrollToTop() {
  const { pathname } = useLocation();

  useEffect(() => {
    window.scrollTo(0, 0);
  }, [pathname]);

  return null;
}

function App() {
  return (
    <Router>
      <ScrollToTop />
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/form" element={<StudentForm />} />
        <Route path="/recommendation" element={<Recommendation />} />
        <Route path="/career/:careerName" element={<CareerDetails />} />
        <Route path="/about" element={<About />} />
      </Routes>
    </Router>
  );
}

export default App;