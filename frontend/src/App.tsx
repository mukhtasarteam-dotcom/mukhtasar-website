import { Routes, Route } from "react-router-dom";
import Home from "@/pages/Home";
import GameDetails from "@/pages/GameDetails";
import NewsDetails from "@/pages/NewsDetails";
import AdminLogin from "@/pages/AdminLogin";
import AdminDashboard from "@/pages/AdminDashboard";
import { Toaster } from "sonner";

// One <Route> per page in src/pages; BrowserRouter already wraps this in main.tsx.
export default function App() {
  return (
    <>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/games/:universeId" element={<GameDetails />} />
        <Route path="/news/:articleId" element={<NewsDetails />} />
        <Route path="/admin/login" element={<AdminLogin />} />
        <Route path="/admin" element={<AdminDashboard />} />
      </Routes>
      <Toaster position="top-center" theme="dark" />
    </>
  );
}
