import { Link } from 'react-router-dom'
import { FaRoute, FaGithub } from 'react-icons/fa'

const Footer = () => {
  return (
    <footer className="footer">
      <div className="footer-inner">
        <div className="footer-brand">
          <FaRoute />
          <span><i>I</i>tinerary</span>
        </div>

        <div className="footer-links">
          <Link to="/">Home</Link>
          <Link to="/trips">My Trips</Link>
          <a
            href="https://github.com/Anushka-12-Bansode/Trip-Itinerary"
            target="_blank"
            rel="noreferrer"
          >
            <FaGithub /> GitHub
          </a>
        </div>
      </div>

      <p className="footer-note">
        Built with React, Django and SQL · © {new Date().getFullYear()} Itinerary
      </p>
    </footer>
  )
}

export default Footer