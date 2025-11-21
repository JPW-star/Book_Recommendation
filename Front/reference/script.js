/**
 * 제공 코드
 */
// 기본 작가, 분류, 도서 데이터 (JavaScript Array)
const categories = categoryRawData
const authors = authorRawData
const books = bookRawData

const container = document.querySelector('#book-list-row')
container.classList.add('container')


function bookRender(books) {
    books.forEach((book) => {
        const card = document.createElement('div')
        const cardClasses = ['card', 'col-12', 'col-sm-6', 'col-md-4', 'col-lg-3']
        cardClasses.forEach((cardClass) => {
            card.classList.add(cardClass)
        })
        card.style.width = '18rem'

        const cardImg = document.createElement('img')
        cardImg.classList.add('card-img-top')
        cardImg.style.height = '80%'
        cardImg.style.objectFit = 'cover'

        const cardBody = document.createElement('div')
        cardBody.classList.add('card-body')

        const cardTitle = document.createElement('h5')
        cardTitle.classList.add('card-title')

        cardBody.appendChild(cardTitle)
        card.appendChild(cardImg)
        card.appendChild(cardBody)

        if (book.title) {
            cardTitle.textContent = book.title
        } else {
            cardTitle = ""
        }

        if (book.cover) {
            cardImg.setAttribute('src', book.cover)
            cardImg.setAttribute('alt', book.title)
        } else {
            cardImg.setAttribute('src', 'stack-of-books.png')
            cardImg.setAttribute('alt', '사진 없음')
        }

        container.appendChild(card)

    })
}

bookRender(books)



// 검색창 ////////////////////////////////////////////////////////////
const filters = document.querySelectorAll('.form-check-input')
let checkedFilter = null

filters.forEach((filter) => {
    filter.addEventListener('input', (e) => {
        checkedFilter = e.target.value
    })
})


const searchBox = document.querySelector('#search-box')
let filteredBooks = []

// 검색된 값을 통해서 필터링 된 책들을 반환한다.
const filterTheBook = (e) => {
    filteredBooks = []

    const searchText = e.target.value

    books.forEach((book) => {
        if (checkedFilter === '제목') {
            if (book.title.includes(searchText)) {
                filteredBooks.push(book)
            }
        } else if (checkedFilter == '작가') {
            authors.forEach((author) => {
                if (author.name.includes(searchText)) {
                    if (book.authorId === author.id) {
                        filteredBooks.push(book)
                    }
                }
            })
        } else {
            categories.forEach((category) => {
                if (category.name.includes(searchText)) {
                    if (book.categoryId === category.id) {
                        filteredBooks.push(book)
                    }
                }
            })
        }
    })
}

searchBox.addEventListener('input', filterTheBook)

// 검색 버튼
// 필터링 된 책들을 넣으면 해당 책들을 렌더링한다.
const searchBtn = document.querySelector('#search-btn')
const searchBtnHandler = (e) => {
    e.preventDefault()
    if (searchBox.value === "") {
        alert('장난하냐?')
        bookRender(books)
    } else {
        container.innerHTML = ""
        bookRender(filteredBooks)
    }



}
searchBtn.addEventListener('click', searchBtnHandler)

// 검색 초기화
const resetBtn = document.querySelector('#search-reset')
const resetSearch = () => {
    checkedFilter = ""
    container.innerHTML = ""
    bookRender(books)
}
resetBtn.addEventListener('click', resetSearch)

/////////////////////////////////////////////////////////////////////

// 화면 전환 /////////////////////////////////////////////////////////
const createBtn = document.querySelector('#create-nav')
const homeeBtn = document.querySelector('#home-nav')
const homePage = document.querySelector('#home-container')
const createContainer = document.querySelector('#create-container')
createBtn.addEventListener('click', () => {
    createContainer.classList.remove('d-none')
    homePage.classList.add('d-none')
})
homeeBtn.addEventListener('click', () => {
    createContainer.classList.add('d-none')
    homePage.classList.remove('d-none')
})

////////////////////////////////////////////////////////////////////

// 도서 데이터 추가 //////////////////////////////////////////////////
const newBookTitle = document.querySelector('#title-input')
const newBookAuthor = document.querySelector('#author-input')
const newBookCover = document.querySelector('#img-input')
const newBookDesc = document.querySelector('#desc-input')
const newBookCategory = document.querySelector('#category-input')
const newBookAddBtn = document.querySelector('#new-book-add-btn')
const newBookError = document.querySelector('#create-book-errors')

const newBook = {}

newBookTitle.addEventListener('input', () => {
    const value = newBookTitle.value
    newBook['title'] = value
})

newBookAuthor.addEventListener('input', () => {
    const value = newBookAuthor.value
    authors.forEach((author) => {
        if (author.name === value) {
            newBook['authorId'] = author.id
        }
    })

    const newAuthor = {}
    const newId = authors[authors.length - 1].id + 1
    newAuthor['id'] = newId
    newAuthor['name'] = value
    authors.push(newAuthor)
    newBook['authorId'] = newId
})

newBookCover.addEventListener('input', () => {
    const value = newBookCover.value
    newBook['cover'] = value
})
newBookDesc.addEventListener('input', () => {
    const value = newBookDesc.value
    newBook['description'] = value
})
newBookCategory.addEventListener('input', () => {
    const value = newBookCategory.value

    categories.forEach((category) => {
        if (category.name === value) {
            newBook['categoryId'] = category.id
        }
    })

    const newCategory = {}
    const newId = categories[categories.length - 1].id + 1
    newCategory['id'] = newId
    newCategory['name'] = value
    categories.push(newCategory)
    newBook['categoryId'] = newId
})



newBookAddBtn.addEventListener('click', (e) => {
    e.preventDefault()
    const newBookErrorList = newBookError.querySelectorAll('li')
    if (newBookErrorList) {
        newBookErrorList.forEach((error) => {
            error.remove()
        })
    }
    if (newBook.title === undefined) {
        const errorMessage = document.createElement('li')
        errorMessage.textContent = '제목 입력하세요.'
        newBookError.appendChild(errorMessage)
    }
    if (newBook.authorId === undefined) {
        const errorMessage = document.createElement('li')
        errorMessage.textContent = '작가 입력하세요.'
        newBookError.appendChild(errorMessage)
    }
    if (newBook.description === undefined) {
        const errorMessage = document.createElement('li')
        errorMessage.textContent = '내용 입력하세요.'
        newBookError.appendChild(errorMessage)
    }
    if (newBook.categoryId === undefined) {
        const errorMessage = document.createElement('li')
        errorMessage.textContent = '카테고리 입력하세요.'
        newBookError.appendChild(errorMessage)
    }
    if (!newBook.cover.startWith('http')){
        newBook.cover = ""
    }

})

///////////////////////////////////////////////////////////////////




// 데이터 확인
// console.log(categories.length)
// console.log(categories[0])
// console.log(authors.length)
// console.log(authors[0])
// console.log(books.length)
// console.log(books[0])

/**
 * 대부분의 작업은 script.js에서 진행해도 무방하나 원한다면 js 파일 추가 가능
 * HTML 요소 추가를 위한 `.innerHTML` 사용 금지, 요소의 내용을 비우는 용도로는 사용 가능 (`.innerHTML = ```)
 */

