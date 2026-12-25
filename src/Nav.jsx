import { FaRoute } from 'react-icons/fa'
import { Link } from 'react-router-dom'

const Nav = () => {
  return (
    <div className="navbar">
      <div className="heading">
        <FaRoute />
        <h1><i>I</i>tinerary</h1>
      </div>
      <div className="navlinks">
        <Link to="/">Home</Link>
        <Link to="/trips">My Trips</Link>
      </div>
    </div>
  )
}

export default Nav