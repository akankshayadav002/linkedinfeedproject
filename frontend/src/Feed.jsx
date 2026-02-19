import { useEffect, useState } from "react";
import "./feed.css";

function Feed() {

  const [posts, setPosts] = useState([]);
  const [loading, setLoading] = useState(true);


  useEffect(() => {
    fetchFeed();
  }, []);


  async function fetchFeed() {

    try {

      const res = await fetch("http://127.0.0.1:8000/feed");

      const data = await res.json();

      // initialize UI state fields
      const initializedPosts = data.posts.map(post => ({
        ...post,
        liked: false,
        showComment: false,
        commentText: ""
      }));

      setPosts(initializedPosts);

    } catch (err) {

      console.error(err);

    }

    setLoading(false);

  }


  async function likePost(postUrl, index) {

    try {

      await fetch("http://127.0.0.1:8000/like-post", {

        method: "POST",

        headers: {
          "Content-Type": "application/json"
        },

        body: JSON.stringify({
          post_url: postUrl
        })

      });

      const updated = [...posts];

      updated[index].liked = true;

      setPosts(updated);

    } catch (err) {

      console.error(err);

    }

  }


  function toggleComment(index) {

    const updated = [...posts];

    updated[index].showComment =
      !updated[index].showComment;

    setPosts(updated);

  }


  function updateCommentText(index, text) {

    const updated = [...posts];

    updated[index].commentText = text;

    setPosts(updated);

  }


  async function submitComment(postUrl, index) {

    const comment = posts[index].commentText;

    if (!comment) return;

    try {

      await fetch("http://127.0.0.1:8000/comment-post", {

        method: "POST",

        headers: {
          "Content-Type": "application/json"
        },

        body: JSON.stringify({
          post_url: postUrl,
          comment: comment
        })

      });

      const updated = [...posts];

      updated[index].commentText = "";
      updated[index].showComment = false;

      setPosts(updated);

    } catch (err) {

      console.error(err);

    }

  }


  if (loading)
    return <div className="feed-container">Loading...</div>;


  return (

    <div className="feed-container">

      <h2 className="feed-title">
        LinkedIn Feed
      </h2>


      {posts.map((post, index) => (

        <div className="post-card" key={index}>


          {/* HEADER */}
          <div className="post-header">

            <div className="avatar">

            {post.profile_image ? (

                <img
                src={post.profile_image}
                alt={post.name}
                className="avatar-img"
                />

            ) : (

                <div className="avatar-fallback">
                {post.name
                    ? post.name[0].toUpperCase()
                    : "U"}
                </div>

            )}

            </div>



            <div>

              <div className="username">
                    {post.name || post.username}
                </div>
              
              <div className="headline">
                {post.headline}
                </div>

              <div className="timestamp">
                {post.timestamp}
                </div>

            </div>

          </div>



          {/* POST CONTENT */}
          <div className="post-content">
            {post.text}
          </div>



          {/* ACTION BUTTONS */}
          <div className="post-actions">

            <button
              className={`action-btn ${post.liked ? "liked" : ""}`}
              onClick={() =>
                likePost(post.url, index)
              }
            >
              👍 Like
            </button>


            <button
              className="action-btn"
              onClick={() =>
                toggleComment(index)
              }
            >
              💬 Comment
            </button>

          </div>



          {/* COMMENT BOX */}
          {post.showComment && (

            <div className="comment-box">

              <input

                type="text"

                placeholder="Add a comment..."

                value={post.commentText}

                onChange={(e) =>
                  updateCommentText(
                    index,
                    e.target.value
                  )
                }

              />


              <button
                onClick={() =>
                  submitComment(post.url, index)
                }
              >
                Post
              </button>

            </div>

          )}


        </div>

      ))}

    </div>

  );

}

export default Feed;
