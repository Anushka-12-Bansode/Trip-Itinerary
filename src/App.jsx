import { BrowserRouter, Route, Routes } from "react-router-dom";
import Nav from "./Nav";
import Home from "./Home";
import MyTrips from "./MyTrips";
import Itinerary from "./Itinerary";
import Footer from "./Footer";

function App() {
  return (
    <BrowserRouter>
      <div className="app-layout">
        <Nav />
        <main className="app-main">
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/trips" element={<MyTrips />} />
            <Route path="/itinerary" element={<Itinerary />} />
          </Routes>
        </main>
        <Footer />
      </div>
    </BrowserRouter>
  );
}

export default App;