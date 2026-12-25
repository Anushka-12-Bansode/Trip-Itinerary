import { BrowserRouter, Route, Routes } from "react-router-dom";
import Nav from "./Nav";
import Home from "./Home";
import MyTrips from "./MyTrips";
import Itinerary from "./Itinerary";

function App() {

  return (
    <BrowserRouter>
      <Nav />
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/trips" element={<MyTrips />} />
        <Route path="/Itinerary" element={<Itinerary />}/>
      </Routes>
    </BrowserRouter>
  );
}

export default App;